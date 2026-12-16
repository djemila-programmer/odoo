# -*- coding: utf-8 -*-
from odoo import fields, models
from odoo.exceptions import UserError
from ..models.saf_common import MONTHS


class SafReportCreateWizard(models.TransientModel):
    _name = 'saf.report.create.wizard'
    _description = 'Assistant : nouveau rapport mensuel'

    month = fields.Selection(MONTHS, string='Mois', required=True,
                             default=lambda s: str(fields.Date.context_today(s).month))
    year = fields.Integer('Année', required=True, default=lambda s: fields.Date.context_today(s).year)
    responsible_name = fields.Char('Nom du responsable', required=True, default=lambda s: s.env.user.name)
    compute_auto = fields.Boolean('Pré-remplir depuis les données enregistrées', default=True)

    def action_create(self):
        self.ensure_one()
        existing = self.env['saf.report'].search([('month', '=', self.month), ('year', '=', self.year)], limit=1)
        if existing:
            raise UserError("Un rapport existe déjà pour %s %s (%s). Ouvrez-le depuis la liste des rapports." % (
                dict(MONTHS)[self.month], self.year, existing.name))
        report = self.env['saf.report'].create({
            'month': self.month, 'year': self.year, 'responsible_name': self.responsible_name})
        if self.compute_auto:
            report.action_compute_auto()
        return {
            'type': 'ir.actions.act_window', 'res_model': 'saf.report', 'res_id': report.id,
            'view_mode': 'form', 'target': 'current',
        }


class SafReportRefuseWizard(models.TransientModel):
    _name = 'saf.report.refuse.wizard'
    _description = 'Assistant : refus de rapport'

    report_id = fields.Many2one('saf.report', required=True)
    reason = fields.Text('Motif du refus', required=True)

    def action_confirm(self):
        self.ensure_one()
        self.report_id.action_refuse(self.reason)
        return {'type': 'ir.actions.act_window_close'}
