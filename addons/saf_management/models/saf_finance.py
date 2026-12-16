# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from .saf_common import SITES


class SafInvoice(models.Model):
    _name = 'saf.invoice'
    _description = 'Facture fournisseur / partenaire'
    _inherit = ['mail.thread']
    _order = 'invoice_date desc, id desc'

    name = fields.Char('N° de facture', required=True, tracking=True)
    supplier_id = fields.Many2one('saf.supplier', string='Fournisseur', required=True, tracking=True)
    supplier_kind = fields.Selection(related='supplier_id.kind', store=True, string='Catégorie fournisseur')
    invoice_date = fields.Date('Date de facture', required=True, default=fields.Date.context_today)
    due_date = fields.Date("Date d'échéance")
    invoice_type = fields.Selection([
        ('normal', 'Facture'),
        ('local_transport', 'Facture de transport local'),
        ('prefinancing', 'Préfinancement'),
    ], string='Nature', required=True, default='normal')
    site = fields.Selection(SITES, string='Site concerné')
    amount = fields.Float('Montant (F CFA)', required=True, tracking=True)
    paid_amount = fields.Float('Montant payé (F CFA)', tracking=True)
    residual = fields.Float('Reste à payer (F CFA)', compute='_compute_residual', store=True)
    state = fields.Selection([
        ('unpaid', 'Impayée'),
        ('partial', 'Partiellement payée'),
        ('paid', 'Payée'),
    ], string='Paiement', compute='_compute_residual', store=True)
    note = fields.Char('Remarques')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('amount', 'paid_amount')
    def _compute_residual(self):
        for rec in self:
            rec.residual = max(rec.amount - rec.paid_amount, 0.0)
            if rec.paid_amount <= 0:
                rec.state = 'unpaid'
            elif rec.residual > 0:
                rec.state = 'partial'
            else:
                rec.state = 'paid'

    @api.constrains('amount', 'paid_amount')
    def _check_amounts(self):
        for rec in self:
            if rec.amount < 0 or rec.paid_amount < 0:
                raise ValidationError("Les montants ne peuvent pas être négatifs.")


class SafCashPosition(models.Model):
    _name = 'saf.cash.position'
    _description = 'Position de trésorerie (caisse et banque)'
    _order = 'date desc'

    name = fields.Char(compute='_compute_name', store=True)
    date = fields.Datetime('Date et heure', required=True, default=fields.Datetime.now)
    cash_balance = fields.Float('Solde de caisse (F CFA)')
    bank_balance = fields.Float('Solde du compte en banque (F CFA)')
    total = fields.Float('Total (F CFA)', compute='_compute_total', store=True)
    note = fields.Char('Remarques')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('date')
    def _compute_name(self):
        for rec in self:
            rec.name = 'Trésorerie %s' % (rec.date or '')

    @api.depends('cash_balance', 'bank_balance')
    def _compute_total(self):
        for rec in self:
            rec.total = rec.cash_balance + rec.bank_balance
