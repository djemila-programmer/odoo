# -*- coding: utf-8 -*-
from odoo import api, fields, models
from .saf_common import SITES


class SafDriver(models.Model):
    _name = 'saf.driver'
    _description = 'Chauffeur SAF'
    _inherit = ['mail.thread']
    _order = 'name'

    name = fields.Char('Nom et prénoms', required=True, tracking=True)
    active = fields.Boolean(default=True)
    phone = fields.Char('Téléphone')
    site = fields.Selection(SITES, string='Site de rattachement', tracking=True)
    state = fields.Selection([
        ('applicant', 'Candidat (demande d\'emploi)'),
        ('active', 'En service'),
        ('bench', 'Banc de touche (secours)'),
        ('resigned', 'Démissionnaire'),
    ], string='Statut', default='active', required=True, tracking=True)
    application_date = fields.Date('Date de la demande')
    hire_date = fields.Date("Date de recrutement")
    resignation_date = fields.Date('Date de démission')
    debt = fields.Float('Créance sur le chauffeur (F CFA)', tracking=True,
                        help="Somme que le chauffeur doit à SAF (avances, manquants...).")
    vehicle_ids = fields.One2many('saf.vehicle', 'driver_id', string='Camions affectés')
    incident_ids = fields.One2many('saf.incident', 'driver_id', string='Incidents')
    incident_count = fields.Integer(compute='_compute_incident_count')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('incident_ids')
    def _compute_incident_count(self):
        for rec in self:
            rec.incident_count = len(rec.incident_ids)

    def action_view_incidents(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('saf_management.action_saf_incident')
        action['domain'] = [('driver_id', '=', self.id)]
        action['context'] = {'default_driver_id': self.id}
        return action
