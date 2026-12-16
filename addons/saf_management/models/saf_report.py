# -*- coding: utf-8 -*-
import calendar
from datetime import date, datetime, time, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

from .saf_common import MONTHS, MONTH_NAMES

# Champs techniques de mail.thread / mail.activity.mixin autorisés même sur un rapport verrouillé
_MAIL_PREFIXES = ('message_', 'activity_', 'website_message')


class SafReport(models.Model):
    _name = 'saf.report'
    _description = 'Rapport mensuel SAF (questionnaire de fin de mois)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'year desc, month desc, id desc'

    name = fields.Char('Rapport', compute='_compute_name', store=True)
    month = fields.Selection(MONTHS, string='Mois', required=True, tracking=True,
                             default=lambda s: str(fields.Date.context_today(s).month))
    year = fields.Integer('Année', required=True, tracking=True,
                          default=lambda s: fields.Date.context_today(s).year)
    date_from = fields.Date('Début de période', compute='_compute_period', store=True)
    date_to = fields.Date('Fin de période', compute='_compute_period', store=True)
    period_label = fields.Char('Période', compute='_compute_period', store=True)
    responsible_name = fields.Char('Nom du responsable', required=True, tracking=True,
                                   default=lambda s: s.env.user.name)
    user_id = fields.Many2one('res.users', string='Responsable (utilisateur)', required=True,
                              default=lambda s: s.env.user, tracking=True)
    fill_date = fields.Date('Date de remplissage', default=fields.Date.context_today)
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('validated', 'Validé'),
        ('refused', 'Refusé'),
    ], string='Statut', default='draft', required=True, tracking=True, copy=False)
    submitted_date = fields.Datetime('Soumis le', readonly=True, copy=False)
    validated_by = fields.Many2one('res.users', string='Validé par', readonly=True, copy=False)
    validated_date = fields.Datetime('Validé le', readonly=True, copy=False)
    refusal_reason = fields.Text('Motif du refus', readonly=True, copy=False)
    line_ids = fields.One2many('saf.report.line', 'report_id', string='Indicateurs')
    line_count = fields.Integer(compute='_compute_progress')
    answered_count = fields.Integer('Indicateurs renseignés', compute='_compute_progress')
    progress = fields.Float('Avancement (%)', compute='_compute_progress')
    anomaly_count = fields.Integer("Anomalies du document d'origine", compute='_compute_progress')
    revenue = fields.Float("Chiffre d'affaires (F CFA)", compute='_compute_kpis', store=True)
    charges = fields.Float('Charges (F CFA)', compute='_compute_kpis', store=True)
    result = fields.Float('Résultat (F CFA)', compute='_compute_kpis', store=True)
    is_late = fields.Boolean('En retard', compute='_compute_is_late', search='_search_is_late')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)
    notes = fields.Text('Commentaires généraux')

    _period_uniq = models.Constraint(
        'UNIQUE(month, year, company_id)',
        "Un rapport existe déjà pour ce mois et cette année.")

    # ------------------------------------------------------------------ calculs
    @api.depends('month', 'year')
    def _compute_period(self):
        for rec in self:
            if rec.month and rec.year and 1900 < rec.year < 2200:
                m = int(rec.month)
                last = calendar.monthrange(rec.year, m)[1]
                rec.date_from = date(rec.year, m, 1)
                rec.date_to = date(rec.year, m, last)
                rec.period_label = 'du 1er au %d %s %d' % (last, MONTH_NAMES[m].lower(), rec.year)
            else:
                rec.date_from = rec.date_to = False
                rec.period_label = False

    @api.depends('month', 'year')
    def _compute_name(self):
        for rec in self:
            rec.name = 'Rapport %s %s' % (MONTH_NAMES.get(int(rec.month), '') if rec.month else '', rec.year or '')

    @api.depends('line_ids.answered', 'line_ids.anomaly_note')
    def _compute_progress(self):
        for rec in self:
            total = len(rec.line_ids)
            done = len(rec.line_ids.filtered('answered'))
            rec.line_count = total
            rec.answered_count = done
            rec.progress = (100.0 * done / total) if total else 0.0
            rec.anomaly_count = len(rec.line_ids.filtered('anomaly_note'))

    @api.depends('line_ids.value', 'line_ids.key')
    def _compute_kpis(self):
        for rec in self:
            by_key = {l.key: l for l in rec.line_ids}
            rec.revenue = by_key['revenue'].value if 'revenue' in by_key else 0.0
            rec.charges = by_key['charges'].value if 'charges' in by_key else 0.0
            rec.result = by_key['result'].value if 'result' in by_key else 0.0

    def _compute_is_late(self):
        today = fields.Date.context_today(self)
        for rec in self:
            # Délai du questionnaire : le 1er du mois suivant à 18h (cf. cahier des besoins)
            rec.is_late = bool(rec.date_to and rec.state in ('draft', 'refused') and today > rec.date_to
                               and (today - rec.date_to).days > 1)

    def _search_is_late(self, operator, value):
        """Même règle que _compute_is_late : non soumis et fin de période dépassée de plus d'un jour."""
        limit = fields.Date.context_today(self) - timedelta(days=1)
        domain = ['&', ('state', 'in', ('draft', 'refused')), ('date_to', '<', limit)]
        if operator in ('in', 'not in'):          # Odoo 19 normalise ('=', True) en ('in', [True])
            vals = set(value)
            if vals >= {True, False}:
                return [(1, '=', 1)] if operator == 'in' else [(0, '=', 1)]
            positive = (True in vals) == (operator == 'in')
        else:
            positive = bool(value) == (operator == '=')
        return domain if positive else ['!'] + domain

    @api.constrains('year')
    def _check_year(self):
        for rec in self:
            if not 2000 <= rec.year <= 2100:
                raise ValidationError("L'année doit être comprise entre 2000 et 2100.")

    # ------------------------------------------------------------ textes période
    def _period_texts(self):
        self.ensure_one()
        m = int(self.month)
        mname = MONTH_NAMES[m].lower()
        last = self.date_to.day
        return {
            '{period}': 'du 1er au %d %s %d' % (last, mname, self.year),
            '{end}': '%d %s %d' % (last, mname, self.year),
            '{month_label}': '%s %d' % (mname, self.year),
        }

    def _render_label(self, indicator):
        self.ensure_one()
        label = indicator.label
        for k, v in self._period_texts().items():
            label = label.replace(k, v)
        return label

    # ----------------------------------------------------------- création/écriture
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            if not rec.line_ids:
                rec._generate_lines()
        return records

    def _generate_lines(self):
        """Crée une ligne par indicateur actif du catalogue."""
        Line = self.env['saf.report.line'].with_context(saf_internal=True)
        for rec in self:
            vals = [{
                'report_id': rec.id,
                'indicator_id': ind.id,
                'name': rec._render_label(ind),
            } for ind in self.env['saf.indicator'].search([])]
            Line.create(vals)

    def write(self, vals):
        if not self.env.context.get('saf_internal'):
            for rec in self:
                if rec.state == 'validated':
                    extra = [k for k in vals if not k.startswith(_MAIL_PREFIXES)]
                    if extra:
                        raise UserError(
                            "Le rapport « %s » est VALIDÉ : il est protégé contre toute modification. "
                            "Un administrateur doit d'abord le remettre en brouillon." % rec.name)
                elif rec.state == 'submitted' and not self.env.user.saf_is_admin():
                    extra = [k for k in vals if not k.startswith(_MAIL_PREFIXES)]
                    if extra:
                        raise UserError("Le rapport « %s » est soumis et en attente de validation." % rec.name)
        res = super().write(vals)
        if {'month', 'year'} & set(vals):
            for rec in self:
                for line in rec.line_ids:
                    line.with_context(saf_internal=True).name = rec._render_label(line.indicator_id)
        return res

    def unlink(self):
        for rec in self:
            if rec.state in ('validated', 'submitted'):
                raise UserError("Impossible de supprimer un rapport soumis ou validé.")
        return super().unlink()

    # ----------------------------------------------------------------- contrôles
    def _check_lines_editable(self):
        for rec in self:
            if rec.state in ('draft', 'refused'):
                continue
            if rec.state == 'submitted' and self.env.user.saf_is_admin():
                continue
            raise UserError("Le rapport « %s » n'est plus modifiable (statut : %s)." % (
                rec.name, dict(rec._fields['state'].selection)[rec.state]))

    def _admin_users(self):
        return self.env.ref('saf_management.group_saf_admin').all_user_ids.filtered(
            lambda u: u.active and not u.share)

    # --------------------------------------------------------------- calculs auto
    def action_compute_auto(self):
        """Renseigne les indicateurs calculables depuis les opérations enregistrées."""
        for rec in self:
            rec._check_lines_editable()
            values = rec._auto_values()
            for line in rec.line_ids.filtered(lambda l: l.indicator_id.can_auto):
                if line.key not in values:
                    continue
                v = values[line.key]
                vals = {'answered': True}
                if isinstance(v, str):
                    vals['value_text'] = v
                elif isinstance(v, tuple):
                    vals['value'], vals['value_2'] = v
                else:
                    vals['value'] = v
                line.with_context(saf_internal=True).write(vals)
            rec._recompute_derived()
            rec.message_post(body="Indicateurs calculés automatiquement à partir des données enregistrées.")
        return True

    def _auto_values(self):
        """Retourne {clé_indicateur: valeur | (v1, v2) | texte}. Pour les indicateurs « à date »
        (stocks, effectifs, impayés), la valeur reflète l'état au moment du calcul."""
        self.ensure_one()
        E = self.env
        df, dt = self.date_from, self.date_to
        cutoff = datetime.combine(dt, time(23, 59, 59))

        T = [('load_date', '>=', df), ('load_date', '<=', dt)]
        F = [('date', '>=', df), ('date', '<=', dt)]

        def trips(extra=()):
            return E['saf.trip'].search(T + list(extra))

        def fuel(extra=()):
            return E['saf.fuel'].search(F + list(extra))

        def maint(extra=()):
            return E['saf.maintenance'].search(F + list(extra))

        def vouchers(extra=()):
            return E['saf.voucher'].search(F + list(extra))

        def tires(site):
            return sum(E['saf.tire.usage'].search(F + [('site', '=', site)]).mapped('quantity'))

        def stock(kind, site):
            return sum(E['saf.stock.item'].search([('kind', '=', kind), ('site', '=', site)]).mapped('quantity'))

        def incidents(kind):
            return E['saf.incident'].search(F + [('kind', '=', kind)])

        def unpaid(kind):
            inv = E['saf.invoice'].search([('supplier_kind', '=', kind), ('invoice_date', '<=', dt),
                                            ('state', '!=', 'paid')])
            return sum(inv.mapped('residual'))

        def invoiced(domain):
            inv = E['saf.invoice'].search([('invoice_date', '>=', df), ('invoice_date', '<=', dt)] + domain)
            return sum(inv.mapped('amount'))

        def prefin(site):
            inv = E['saf.invoice'].search([('invoice_type', '=', 'prefinancing'), ('site', '=', site),
                                            ('invoice_date', '<=', dt)])
            return sum(inv.mapped('residual'))

        cash = E['saf.cash.position'].search([('date', '<=', cutoff)], order='date desc', limit=1)
        parts = E['saf.stock.item'].search([('kind', '=', 'part'), ('quantity', '>', 0)])
        site_names = {'ouaga': 'Ouaga', 'bobo': 'Bobo'}
        Veh, Drv = E['saf.vehicle'], E['saf.driver']

        return {
            'trucks_loaded_abj': len(trips([('loading_site', '=', 'abidjan')])),
            'trucks_loaded_socodifa': len(trips([('client', '=', 'socodifa')])),
            'fuel_amount_abj': sum(fuel([('site', '=', 'abidjan')]).mapped('amount')),
            'maint_abj': sum(maint([('site', '=', 'abidjan')]).mapped('cost')),
            'maint_bobo': sum(maint([('site', '=', 'bobo')]).mapped('cost')),
            'maint_ouaga': sum(maint([('site', '=', 'ouaga')]).mapped('cost')),
            'crossed_border': len(trips([('crossed_border', '=', True)])),
            'not_crossed': len(trips([('crossed_border', '=', False)])),
            'fuel_liters_total': sum(fuel().mapped('liters')),
            'vouchers_count': len(vouchers()),
            'vouchers_unloaded_count': len(vouchers([('loaded', '=', False)])),
            'vouchers_value': sum(vouchers().mapped('value')),
            'vouchers_unloaded_value': sum(vouchers([('loaded', '=', False)]).mapped('value')),
            'tires_ouaga': tires('ouaga'),
            'tires_bobo': tires('bobo'),
            'tires_abj': tires('abidjan'),
            'stock_tires': (stock('tire', 'ouaga'), stock('tire', 'bobo')),
            'stock_filters': (stock('filter', 'bobo'), stock('filter', 'ouaga')),
            'oil_changes': (len(maint([('kind', '=', 'oil_change'), ('brand', '=', 'mercedes')])),
                            len(maint([('kind', '=', 'oil_change'), ('brand', '=', 'sinotruk')]))),
            'local_trips': len(trips([('is_local', '=', True)])),
            'local_trips_socodifa': len(trips([('is_local', '=', True), ('to_socodifa_warehouse', '=', True)])),
            'cash_bank': (cash.cash_balance, cash.bank_balance) if cash else (0.0, 0.0),
            'unpaid_sofao': unpaid('sofao'),
            'unpaid_socodifa': unpaid('socodifa'),
            'prefinancing': (prefin('ouaga'), prefin('abidjan')),
            'invoice_local_transport': invoiced([('invoice_type', '=', 'local_transport')]),
            'unpaid_sitarail': unpaid('sitarail'),
            'unpaid_sonabhy': unpaid('sonabhy'),
            'invoice_automaster': invoiced([('supplier_kind', '=', 'automaster')]),
            'invoice_others': invoiced([('supplier_kind', '=', 'other')]),
            'sonabhy_vouchers': len(fuel([('source', '=', 'sonabhy')])),
            'trucks_unloaded': len(trips([('unloaded', '=', True)])),
            'trucks_not_unloaded': len(trips([('unloaded', '=', False)])),
            'spare_parts_list': '\n'.join('%s — %s : %g' % (site_names[p.site], p.name, p.quantity)
                                          for p in parts) or 'Aucune pièce en stock.',
            'accidents': len(incidents('accident')),
            'immobilised': Veh.search_count([('state', '=', 'immobilised')]),
            'drivers_count': Drv.search_count([('state', 'in', ('active', 'bench'))]),
            'absences': len(incidents('absence')),
            'letters': len(incidents('letter')),
            'resignations': Drv.search_count([('resignation_date', '>=', df), ('resignation_date', '<=', dt)]),
            'bench': Drv.search_count([('state', '=', 'bench')]),
            'recruited': Drv.search_count([('hire_date', '>=', df), ('hire_date', '<=', dt)]),
            'applicants': Drv.search_count([('state', '=', 'applicant')]),
            'active_trucks': Veh.search_count([('state', '=', 'active')]),
            'shortages': sum(incidents('shortage').mapped('amount')),
            'drivers_debt': sum(Drv.search([('state', 'in', ('active', 'bench'))]).mapped('debt')),
            'revenue': sum(trips().mapped('revenue')),
        }

    def _recompute_derived(self):
        """n° 17 = n° 14 + 15 + 16 ; n° 50 = n° 49 − n° 48."""
        for rec in self:
            L = {l.key: l for l in rec.line_ids}
            ctx = rec.line_ids.with_context(saf_internal=True)
            if 'tires_total' in L:
                total = sum(L[k].value for k in ('tires_ouaga', 'tires_bobo', 'tires_abj') if k in L)
                L['tires_total'].with_context(saf_internal=True).write({'value': total, 'answered': True})
            if 'result' in L and 'revenue' in L and 'charges' in L:
                L['result'].with_context(saf_internal=True).write(
                    {'value': L['revenue'].value - L['charges'].value, 'answered': True})
            del ctx

    def action_confirm_zeros(self):
        """Marque comme renseignés les indicateurs laissés à zéro (valeur 0 confirmée)."""
        for rec in self:
            rec._check_lines_editable()
            rec.line_ids.filtered(lambda l: not l.answered and not l.value_text).with_context(
                saf_internal=True).write({'answered': True})
        return True

    # ------------------------------------------------------------------ workflow
    def _missing_required(self):
        self.ensure_one()
        return self.line_ids.filtered(lambda l: l.indicator_id.required and not l.answered)

    def action_submit(self):
        for rec in self:
            if rec.state not in ('draft', 'refused'):
                raise UserError("Seul un rapport en brouillon ou refusé peut être soumis.")
            if rec.user_id != self.env.user and not self.env.user.saf_is_admin():
                raise UserError("Seul le responsable du rapport peut le soumettre.")
            missing = rec._missing_required()
            if missing:
                raise UserError(
                    "Impossible de soumettre : %d indicateur(s) obligatoire(s) non renseigné(s) :\n%s\n\n"
                    "Astuce : si la valeur est réellement 0, utilisez « Confirmer les zéros »." % (
                        len(missing), '\n'.join('• n° %s — %s' % (l.number, l.name) for l in missing[:15])))
            # Transition de statut : contrôles d'accès déjà faits ci-dessus (propriétaire ou admin).
            # sudo() évite que la règle d'enregistrement « non soumis » bloque le passage à « Soumis ».
            rec.sudo().with_context(saf_internal=True).write({
                'state': 'submitted', 'submitted_date': fields.Datetime.now(), 'refusal_reason': False})
            for admin in rec._admin_users():
                rec.sudo().activity_schedule(
                    'mail.mail_activity_data_todo', user_id=admin.id,
                    summary='Valider le %s' % rec.name.lower(),
                    note='%s a soumis le rapport mensuel. Merci de le contrôler et de le valider.' % rec.responsible_name)
        return True

    def action_validate(self):
        if not self.env.user.saf_is_admin():
            raise UserError("Seul un administrateur peut valider un rapport.")
        for rec in self:
            if rec.state != 'submitted':
                raise UserError("Seul un rapport soumis peut être validé.")
            rec.with_context(saf_internal=True).write({
                'state': 'validated', 'validated_by': self.env.user.id,
                'validated_date': fields.Datetime.now()})
            rec.activity_feedback(['mail.mail_activity_data_todo'])
            rec.message_post(body="Rapport validé et verrouillé par %s." % self.env.user.name,
                             partner_ids=rec.user_id.partner_id.ids)
        return True

    def action_refuse(self, reason=None):
        if not self.env.user.saf_is_admin():
            raise UserError("Seul un administrateur peut refuser un rapport.")
        for rec in self:
            if rec.state != 'submitted':
                raise UserError("Seul un rapport soumis peut être refusé.")
            rec.with_context(saf_internal=True).write({'state': 'refused', 'refusal_reason': reason})
            rec.activity_feedback(['mail.mail_activity_data_todo'])
            rec.message_post(body="Rapport refusé. Motif : %s" % (reason or '—'),
                             partner_ids=rec.user_id.partner_id.ids)
            rec.activity_schedule('mail.mail_activity_data_todo', user_id=rec.user_id.id,
                                  summary='Corriger le %s' % rec.name.lower(),
                                  note='Motif du refus : %s' % (reason or '—'))
        return True

    def action_open_refuse_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window', 'name': 'Refuser le rapport',
            'res_model': 'saf.report.refuse.wizard', 'view_mode': 'form', 'target': 'new',
            'context': {'default_report_id': self.id},
        }

    def action_reset_draft(self):
        if not self.env.user.saf_is_admin():
            raise UserError("Seul un administrateur peut remettre un rapport en brouillon.")
        for rec in self:
            rec.with_context(saf_internal=True).write({
                'state': 'draft', 'validated_by': False, 'validated_date': False, 'submitted_date': False})
            rec.message_post(body="Rapport remis en brouillon par %s." % self.env.user.name)
        return True

    # ------------------------------------------------------------------- exports
    def action_export_xlsx(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_url', 'url': '/saf/report/%d/xlsx' % self.id, 'target': 'self'}

    def action_open_entry(self):
        """Saisie détaillée : indicateurs du rapport regroupés par catégorie."""
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('saf_management.action_saf_report_line_entry')
        action['domain'] = [('report_id', '=', self.id)]
        action['name'] = 'Saisie — %s' % self.name
        return action

    def action_view_anomalies(self):
        action = self.env['ir.actions.act_window']._for_xml_id('saf_management.action_saf_indicator')
        action['domain'] = [('has_anomaly', '=', True)]
        return action

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref('saf_management.action_report_saf_report').report_action(self)

    # ---------------------------------------------------------------- utilitaires
    def lines_by_category(self):
        """Lignes regroupées par catégorie pour le rapport PDF."""
        self.ensure_one()
        cats = dict(self.env['saf.indicator']._fields['category'].selection)
        groups = {}
        for line in self.line_ids.sorted('sequence'):
            groups.setdefault(line.category, self.env['saf.report.line'])
            groups[line.category] |= line
        return [(cats[c], lines) for c, lines in groups.items()]
