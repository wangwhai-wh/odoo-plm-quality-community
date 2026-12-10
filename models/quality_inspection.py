# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class QualityInspection(models.Model):
    _name = 'quality.inspection'
    _description = 'Quality Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char('Reference', default='New', copy=False, readonly=True, index='btree')
    inspection_type = fields.Selection([
        ('incoming', 'Incoming (IQC)'),
        ('process', 'Process (IPQC)'),
        ('finished', 'Finished (FQC)'),
    ], 'Inspection Stage', required=True, tracking=True)
    product_id = fields.Many2one(
        'product.product', 'Product', required=True, tracking=True,
        domain="[('type', 'in', ['consu', 'product'])]", check_company=True)
    partner_id = fields.Many2one(
        'res.partner', 'Supplier',
        domain="[('supplier_rank', '>', 0)]", help='Supplier for incoming inspection (IQC).')
    production_id = fields.Many2one(
        'mrp.production', 'Manufacturing Order', readonly=True, check_company=True)
    purchase_id = fields.Many2one(
        'purchase.order', 'Purchase Order', readonly=True, check_company=True)
    origin = fields.Char('Source Document', help='Reference of the source MO / PO / plan document.')
    qty = fields.Float('Inspected Quantity', default=1.0, required=True, digits='Product Unit')
    uom_id = fields.Many2one('uom.uom', 'Unit', required=True)
    location_id = fields.Many2one('stock.location', 'Location', check_company=True)
    inspector_id = fields.Many2one('res.users', 'Inspector', default=lambda self: self.env.user)
    date_inspection = fields.Datetime('Inspection Date', default=fields.Datetime.now, tracking=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
        ('concession', 'Concession Accepted'),
        ('cancel', 'Cancelled'),
    ], default='draft', tracking=True, index=True)

    line_ids = fields.One2many('quality.inspection.line', 'inspection_id', 'Check Lines', copy=True)
    line_pass_count = fields.Integer('Passed Items', compute='_compute_line_result', store=True)
    line_fail_count = fields.Integer('Failed Items', compute='_compute_line_result', store=True)

    disposition = fields.Selection([
        ('none', 'No Action'),
        ('rework', 'Rework Notice'),
        ('return', 'Return to Supplier'),
        ('concession', 'Concession Acceptance'),
    ], 'Disposition', default='none', tracking=True)
    fail_reason = fields.Text('Failure Reason')
    disposition_note = fields.Text('Disposition Note')
    concession_approver_id = fields.Many2one('res.users', 'Concession Approver')
    note = fields.Html('Notes')
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company)

    @api.depends('line_ids.result')
    def _compute_line_result(self):
        for rec in self:
            rec.line_pass_count = len(rec.line_ids.filtered(lambda l: l.result == 'pass'))
            rec.line_fail_count = len(rec.line_ids.filtered(lambda l: l.result == 'fail'))

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.uom_id = self.product_id.uom_id

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('quality.inspection') or '/'
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Workflow actions
    # ------------------------------------------------------------------
    def action_start(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only a draft inspection can be started.'))
            if not rec.line_ids:
                raise UserError(_('Please add at least one check line before starting the inspection.'))
            rec.state = 'in_progress'
            rec.message_post(body=_('Inspection %s started.', rec.name))

    def action_pass(self):
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError(_('Only an inspection in progress can be marked as passed.'))
            if not rec.line_ids:
                raise UserError(_('Please add at least one check line.'))
            if rec.line_ids.filtered(lambda l: not l.result):
                raise UserError(_('Please record the result of every check line before judging the inspection.'))
            if rec.line_fail_count > 0:
                raise UserError(_('There are failed check lines; mark the inspection as failed instead of passed.'))
            rec.state = 'passed'
            rec.disposition = 'none'
            rec.message_post(body=_('Inspection %s passed.', rec.name))

    def action_fail(self):
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError(_('Only an inspection in progress can be marked as failed.'))
            if not rec.line_ids:
                raise UserError(_('Please add at least one check line.'))
            if not rec.fail_reason:
                raise UserError(_('Please fill in the failure reason before marking the inspection as failed.'))
            rec.state = 'failed'
            rec.message_post(body=_('Inspection %s failed: %s', rec.name, rec.fail_reason))

    def action_rework(self):
        for rec in self:
            if rec.state != 'failed':
                raise UserError(_('A rework notice can only be issued on a failed inspection.'))
            rec.disposition = 'rework'
            body = _('Rework notice issued for inspection %s.', rec.name)
            rec.message_post(body=body)
            if rec.production_id:
                rec.production_id.message_post(body=body)

    def action_return_supplier(self):
        for rec in self:
            if rec.state != 'failed':
                raise UserError(_('A supplier return can only be requested on a failed inspection.'))
            if rec.inspection_type != 'incoming':
                raise UserError(_('Returning to the supplier only applies to an incoming inspection (IQC).'))
            rec.disposition = 'return'
            body = _('Return to supplier requested for inspection %s.', rec.name)
            rec.message_post(body=body)
            if rec.purchase_id:
                rec.purchase_id.message_post(body=body)

    def action_concession(self):
        for rec in self:
            if rec.state != 'failed':
                raise UserError(_('Concession acceptance is only possible on a failed inspection.'))
            if not (rec.disposition_note or '').strip():
                raise UserError(_('Please describe why the deviation can be accepted (Disposition Note) before conceding.'))
            rec.disposition = 'concession'
            rec.concession_approver_id = self.env.user
            rec.state = 'concession'
            rec.message_post(body=_('Inspection %s accepted by concession.', rec.name))

    def action_draft(self):
        for rec in self:
            if rec.state not in ('failed', 'cancel', 'in_progress'):
                raise UserError(_('Only a failed, cancelled or in-progress inspection can be reset to draft.'))
        self.write({'state': 'draft'})

    def action_cancel(self):
        for rec in self:
            if rec.state in ('passed', 'concession'):
                raise UserError(_('A passed or conceded inspection cannot be cancelled.'))
        self.write({'state': 'cancel'})
