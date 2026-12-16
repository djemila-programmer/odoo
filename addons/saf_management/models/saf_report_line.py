# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError

_VALUE_FIELDS = {'value', 'value_2', 'value_text'}


def _fmt(number, unit=None):
    txt = '{:,.0f}'.format(number).replace(',', '\u202f')
    return '%s F' % txt if unit == 'amount' else txt


class SafReportLine(models.Model):
    _name = 'saf.report.line'
    _description = 'Ligne du rapport mensuel (indicateur)'
    _order = 'report_id, sequence'

    report_id = fields.Many2one('saf.report', required=True, ondelete='cascade', index=True)
    indicator_id = fields.Many2one('saf.indicator', required=True, ondelete='restrict')
    name = fields.Char('Indicateur', readonly=True)
    sequence = fields.Integer(related='indicator_id.sequence', store=True)
    number = fields.Integer('N°', related='indicator_id.number', store=True)
    key = fields.Char(related='indicator_id.key', store=True)
    category = fields.Selection(related='indicator_id.category', store=True)
    unit = fields.Selection(related='indicator_id.unit', store=True)
    label_original = fields.Text(related='indicator_id.label_original')
    part1_label = fields.Char(related='indicator_id.part1_label')
    part2_label = fields.Char(related='indicator_id.part2_label')
    is_dual = fields.Boolean(related='indicator_id.is_dual')
    is_derived = fields.Boolean(related='indicator_id.is_derived')
    can_auto = fields.Boolean(related='indicator_id.can_auto')
    anomaly_note = fields.Text(related='indicator_id.anomaly_note')

    value = fields.Float('Valeur', digits=(16, 0))
    value_2 = fields.Float('2e valeur', digits=(16, 0))
    value_text = fields.Text('Texte')
    answered = fields.Boolean('Renseigné', default=False)
    display_value = fields.Char('Réponse', compute='_compute_display_value')
    can_edit = fields.Boolean(compute='_compute_can_edit')
    parts_hint = fields.Char('Valeurs attendues', compute='_compute_parts_hint')

    report_state = fields.Selection(related='report_id.state')
    report_month = fields.Selection(related='report_id.month', store=True)
    report_year = fields.Integer(related='report_id.year', store=True)
    report_date = fields.Date(related='report_id.date_from', store=True)
    report_user_id = fields.Many2one(related='report_id.user_id', store=True)

    _line_uniq = models.Constraint('UNIQUE(report_id, indicator_id)',
                                   "Cet indicateur existe déjà dans ce rapport.")

    @api.depends('value', 'value_2', 'value_text', 'unit', 'answered')
    def _compute_display_value(self):
        for rec in self:
            if rec.unit == 'text':
                rec.display_value = rec.value_text or ''
            elif not rec.answered:
                rec.display_value = '—'
            elif rec.is_dual:
                rec.display_value = '%s : %s  |  %s : %s' % (
                    rec.part1_label, _fmt(rec.value, rec.unit), rec.part2_label, _fmt(rec.value_2, rec.unit))
            else:
                rec.display_value = _fmt(rec.value, rec.unit)

    @api.depends('part1_label', 'part2_label')
    def _compute_parts_hint(self):
        for rec in self:
            rec.parts_hint = ('%s | %s' % (rec.part1_label, rec.part2_label)) if rec.is_dual else ''

    def _compute_can_edit(self):
        admin = self.env.user.saf_is_admin()
        for rec in self:
            rec.can_edit = rec.report_state in ('draft', 'refused') or (rec.report_state == 'submitted' and admin)

    # ------------------------------------------------------------- protection
    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get('saf_internal'):
            raise UserError("Les lignes d'un rapport sont générées automatiquement et ne peuvent pas être créées à la main.")
        return super().create(vals_list)

    def write(self, vals):
        internal = self.env.context.get('saf_internal')
        touches_value = bool(_VALUE_FIELDS & set(vals)) or 'answered' in vals
        if not internal and touches_value:
            self.mapped('report_id')._check_lines_editable()
            if self.filtered('is_derived'):
                raise UserError("Cet indicateur est calculé automatiquement et ne peut pas être modifié.")
            if _VALUE_FIELDS & set(vals) and 'answered' not in vals:
                vals = dict(vals, answered=True)
        elif not internal and not set(vals) <= {'name'}:
            raise UserError("Modification non autorisée sur cette ligne.")
        res = super().write(vals)
        if not internal and touches_value:
            self.mapped('report_id')._recompute_derived()
        return res

    def unlink(self):
        if not self.env.context.get('saf_internal'):
            raise UserError("Les lignes d'un rapport ne peuvent pas être supprimées.")
        return super().unlink()
