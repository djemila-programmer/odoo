# -*- coding: utf-8 -*-
from odoo import api, fields, models


class SafSupplier(models.Model):
    _name = 'saf.supplier'
    _description = 'Fournisseur / partenaire SAF'
    _inherit = ['mail.thread']
    _order = 'name'

    name = fields.Char('Nom', required=True, tracking=True)
    active = fields.Boolean(default=True)
    kind = fields.Selection([
        ('sofao', 'SOFAO GROUPE'),
        ('socodifa', 'SOCODIFA'),
        ('sitarail', 'SITARAIL'),
        ('sonabhy', 'SONABHY'),
        ('automaster', 'Auto Master'),
        ('other', 'Autre fournisseur'),
    ], string='Catégorie', required=True, default='other', tracking=True,
        help="Les catégories nommées correspondent aux fournisseurs cités dans le questionnaire mensuel.")
    phone = fields.Char('Téléphone')
    email = fields.Char('E-mail')
    address = fields.Text('Adresse')
    invoice_ids = fields.One2many('saf.invoice', 'supplier_id')
    invoice_count = fields.Integer(compute='_compute_invoices')
    unpaid_total = fields.Float('Impayés (F CFA)', compute='_compute_invoices')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('invoice_ids.residual')
    def _compute_invoices(self):
        for rec in self:
            rec.invoice_count = len(rec.invoice_ids)
            rec.unpaid_total = sum(rec.invoice_ids.mapped('residual'))

    def action_view_invoices(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('saf_management.action_saf_invoice')
        action['domain'] = [('supplier_id', '=', self.id)]
        action['context'] = {'default_supplier_id': self.id}
        return action
