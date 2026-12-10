# -*- coding: utf-8 -*-
from odoo import api, fields, models


class QualityInspectionLine(models.Model):
    _name = 'quality.inspection.line'
    _description = 'Quality Inspection Line'
    _order = 'sequence, id'

    inspection_id = fields.Many2one(
        'quality.inspection', 'Inspection', required=True,
        index=True, ondelete='cascade')
    template_id = fields.Many2one('quality.check.template', 'From Template')
    sequence = fields.Integer(default=10)
    name = fields.Char('Check Item', required=True, translate=True)
    criterion = fields.Text('Acceptance Criterion', translate=True)
    uom_id = fields.Many2one('uom.uom', 'Unit')
    measured_value = fields.Char('Measured Value')
    result = fields.Selection([
        ('pass', 'Pass'),
        ('fail', 'Fail'),
        ('na', 'N/A'),
    ], 'Result',
        help='Leave empty while the item is not checked yet: a line must not default to "Pass". '
             'The inspection cannot be judged until every line has a result.')
    remark = fields.Text('Remark')

    @api.onchange('template_id')
    def _onchange_template_id(self):
        if self.template_id:
            self.name = self.template_id.name
            self.criterion = self.template_id.criterion
            self.uom_id = self.template_id.uom_id
