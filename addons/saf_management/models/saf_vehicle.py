# -*- coding: utf-8 -*-
from odoo import api, fields, models
from .saf_common import SITES


class SafVehicle(models.Model):
    _name = 'saf.vehicle'
    _description = 'Camion SAF'
    _inherit = ['mail.thread']
    _order = 'name'

    name = fields.Char('Immatriculation', required=True, tracking=True)
    active = fields.Boolean(default=True)
    brand = fields.Selection([
        ('mercedes', 'Mercedes'),
        ('sinotruk', 'Sinotruk'),
        ('other', 'Autre'),
    ], string='Marque', default='mercedes', required=True)
    model_name = fields.Char('Modèle')
    year = fields.Integer('Année de mise en service')
    capacity = fields.Float('Charge utile (tonnes)')
    site = fields.Selection(SITES, string='Site de rattachement')
    state = fields.Selection([
        ('active', 'Actif'),
        ('immobilised', 'Immobilisé'),
        ('out', 'Hors service'),
    ], string='Statut', default='active', required=True, tracking=True)
    immobilisation_reason = fields.Char("Motif d'immobilisation")
    driver_id = fields.Many2one('saf.driver', string='Chauffeur principal', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    trip_ids = fields.One2many('saf.trip', 'vehicle_id')
    fuel_ids = fields.One2many('saf.fuel', 'vehicle_id')
    maintenance_ids = fields.One2many('saf.maintenance', 'vehicle_id')
    trip_count = fields.Integer(compute='_compute_counts')
    fuel_count = fields.Integer(compute='_compute_counts')
    maintenance_count = fields.Integer(compute='_compute_counts')
    fuel_total = fields.Float('Total carburant (F CFA)', compute='_compute_counts')
    maintenance_total = fields.Float('Total entretien (F CFA)', compute='_compute_counts')

    _name_uniq = models.Constraint('UNIQUE(name, company_id)',
                                   "Cette immatriculation existe déjà.")

    @api.depends('trip_ids', 'fuel_ids.amount', 'maintenance_ids.cost')
    def _compute_counts(self):
        for rec in self:
            rec.trip_count = len(rec.trip_ids)
            rec.fuel_count = len(rec.fuel_ids)
            rec.maintenance_count = len(rec.maintenance_ids)
            rec.fuel_total = sum(rec.fuel_ids.mapped('amount'))
            rec.maintenance_total = sum(rec.maintenance_ids.mapped('cost'))

    def _open(self, xmlid, field='vehicle_id'):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id(xmlid)
        action['domain'] = [(field, '=', self.id)]
        action['context'] = {'default_%s' % field: self.id}
        return action

    def action_view_trips(self):
        return self._open('saf_management.action_saf_trip')

    def action_view_fuel(self):
        return self._open('saf_management.action_saf_fuel')

    def action_view_maintenance(self):
        return self._open('saf_management.action_saf_maintenance')

    def action_immobilise(self):
        self.write({'state': 'immobilised'})

    def action_reactivate(self):
        self.write({'state': 'active', 'immobilisation_reason': False})
