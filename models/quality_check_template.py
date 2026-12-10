# -*- coding: utf-8 -*-
from odoo import api, fields, models


class QualityCheckTemplate(models.Model):
    _name = 'quality.check.template'
    _description = 'Quality Check Template'
    _order = 'sequence, id'

    name = fields.Char('Check Item', required=True, translate=True)
    inspection_type = fields.Selection([
        ('incoming', 'Incoming (IQC)'),
        ('process', 'Process (IPQC)'),
        ('finished', 'Finished (FQC)'),
    ], 'Applicable Stage')
    criterion = fields.Text('Acceptance Criterion', translate=True)
    uom_id = fields.Many2one('uom.uom', 'Unit')
    target_value = fields.Char('Target Value')
    tolerance = fields.Char('Tolerance')
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company)
