# -*- coding: utf-8 -*-
"""Données du tableau de bord (composant OWL « saf_management.dashboard »).

Modèle abstrait : aucune donnée stockée, tout est calculé avec les droits de l'utilisateur
connecté (un profil Consultation ne voit donc que ce que les règles d'accès lui permettent).
Aucune valeur n'est inventée : un indicateur sans donnée source vaut 0 ou est absent.
"""
from datetime import date

from odoo import api, models

from .saf_common import MONTH_NAMES, MONTH_SHORT, SITES


def _shift(year, month, delta):
    """(année, mois) décalé de `delta` mois."""
    idx = year * 12 + (month - 1) + delta
    return idx // 12, idx % 12 + 1


def _bounds(year, month):
    ny, nm = _shift(year, month, 1)
    return date(year, month, 1), date(ny, nm, 1)


class SafDashboard(models.AbstractModel):
    _name = 'saf.dashboard'
    _description = 'Tableau de bord SAF (données)'

    @api.model
    def get_data(self, month=None, year=None, site=None):
        today = date.today()
        E = self.env
        site = site or False
        valid_sites = dict(SITES)
        if site not in valid_sites:
            site = False
        sd = (lambda field='site': [(field, '=', site)] if site else [])   # filtre par site

        if not month or not year:
            # Par défaut : le dernier mois qui contient de l'activité (sinon le mois en cours)
            last_trip = E['saf.trip'].search([('load_date', '<=', today)] + sd('loading_site'),
                                             order='load_date desc', limit=1)
            last_fuel = E['saf.fuel'].search([('date', '<=', today)] + sd(), order='date desc', limit=1)
            dates = [d for d in (last_trip.load_date, last_fuel.date) if d]
            ref = max(dates) if dates else today
            month, year = ref.month, ref.year
        month, year = int(month), int(year)

        Veh, Drv = E['saf.vehicle'], E['saf.driver']
        Trip, Fuel, Maint, Tire = E['saf.trip'], E['saf.fuel'], E['saf.maintenance'], E['saf.tire.usage']
        Inv, Rep = E['saf.invoice'], E['saf.report']

        def month_stats(y, m):
            df, dt = _bounds(y, m)
            trips = Trip.search([('load_date', '>=', df), ('load_date', '<', dt)] + sd('loading_site'))
            fuel = Fuel.search([('date', '>=', df), ('date', '<', dt)] + sd())
            maint = Maint.search([('date', '>=', df), ('date', '<', dt)] + sd())
            tires = Tire.search([('date', '>=', df), ('date', '<', dt)] + sd())
            return {
                'trips': len(trips),
                'unloaded': len(trips.filtered('unloaded')),
                'crossed': len(trips.filtered('crossed_border')),
                'fuel_amount': sum(fuel.mapped('amount')),
                'fuel_liters': sum(fuel.mapped('liters')),
                'maintenance': sum(maint.mapped('cost')),
                'tires': sum(tires.mapped('quantity')),
                'revenue': sum(trips.mapped('revenue')),
                'by_site': {k: len(trips.filtered(lambda t: t.loading_site == k)) for k, _n in SITES},
            }

        cur = month_stats(year, month)
        py, pm = _shift(year, month, -1)
        prev = month_stats(py, pm)
        expenses, expenses_prev = cur['fuel_amount'] + cur['maintenance'], prev['fuel_amount'] + prev['maintenance']

        # --- tendance sur 6 mois (se terminant au mois choisi)
        trend = {'labels': [], 'trips': [], 'fuel': [], 'maintenance': [], 'revenue': [], 'expenses': []}
        for i in range(5, -1, -1):
            y, m = _shift(year, month, -i)
            st = cur if i == 0 else month_stats(y, m)
            trend['labels'].append('%s %s' % (MONTH_SHORT[m], str(y)[2:]))
            trend['trips'].append(st['trips'])
            trend['fuel'].append(st['fuel_amount'])
            trend['maintenance'].append(st['maintenance'])
            trend['revenue'].append(st['revenue'])
            trend['expenses'].append(st['fuel_amount'] + st['maintenance'])

        # --- finances : rapports validés (12 derniers) — le rapport est consolidé (tous sites)
        validated = Rep.search([('state', '=', 'validated')], order='year desc, month desc', limit=12)
        validated = validated.sorted(lambda r: (r.year, int(r.month)))
        finance = {
            'labels': ['%s %s' % (MONTH_SHORT[int(r.month)], str(r.year)[2:]) for r in validated],
            'revenue': validated.mapped('revenue'),
            'charges': validated.mapped('charges'),
            'result': validated.mapped('result'),
        }
        last = validated[-1:] if validated else Rep

        # --- parc
        fleet = {s: Veh.search_count([('state', '=', s)] + sd()) for s in ('active', 'immobilised', 'out')}
        drivers = {s: Drv.search_count([('state', '=', s)] + sd()) for s in ('active', 'bench', 'applicant', 'resigned')}

        # --- impayés (filtrés par site si la facture porte un site)
        unpaid_rows = Inv.search([('state', '!=', 'paid')] + sd())
        kinds = dict(E['saf.supplier']._fields['kind'].selection)
        unpaid = {}
        for inv in unpaid_rows:
            unpaid[inv.supplier_kind] = unpaid.get(inv.supplier_kind, 0.0) + inv.residual
        unpaid_total = sum(unpaid.values())
        unpaid_chart = {'labels': [kinds[k] for k in unpaid], 'values': list(unpaid.values())}

        cash = E['saf.cash.position'].search([], order='date desc', limit=1)

        # --- alertes
        stock_alerts = E['saf.stock.item'].search_count([('below_min', '=', True)] + sd())
        pending = Rep.search_count([('state', '=', 'submitted')])
        late_count = Rep.search_count([('is_late', '=', True)])
        is_admin = E.user.has_group('saf_management.group_saf_admin')
        alerts = []
        if fleet['immobilised']:
            alerts.append({'level': 'danger', 'icon': 'fa-pause-circle', 'key': 'immobilised',
                           'title': '%d camion(s) immobilisé(s)' % fleet['immobilised'],
                           'sub': 'Voir la liste des camions concernés'})
        low = E['saf.stock.item'].search([('below_min', '=', True)] + sd(), limit=1)
        if stock_alerts:
            alerts.append({'level': 'warning', 'icon': 'fa-exclamation-triangle', 'key': 'stock',
                           'title': 'Stock faible : %d article(s)' % stock_alerts,
                           'sub': 'Ex. %s (%s)' % (low.name, dict(low._fields['site'].selection)[low.site])})
        if unpaid_total:
            alerts.append({'level': 'warning', 'icon': 'fa-file-text-o', 'key': 'unpaid',
                           'title': 'Factures impayées',
                           'sub': '%s F CFA à régler' % '{:,.0f}'.format(unpaid_total).replace(',', ' ')})
        if pending and is_admin:
            alerts.append({'level': 'info', 'icon': 'fa-info-circle', 'key': 'pending',
                           'title': '%d rapport(s) mensuel(s) en attente' % pending,
                           'sub': 'À contrôler et valider'})
        if late_count:
            alerts.append({'level': 'danger', 'icon': 'fa-clock-o', 'key': 'late',
                           'title': '%d rapport(s) non soumis en retard' % late_count,
                           'sub': 'Échéance : le 1er du mois suivant à 18h'})
        # anomalie de consommation / dépense inhabituelle : seulement si l'historique le permet (>= 3 mois non nuls)
        hist = [v for v in trend['fuel'][:-1] if v > 0]
        if len(hist) >= 3 and cur['fuel_amount'] > 1.5 * (sum(hist) / len(hist)):
            alerts.append({'level': 'warning', 'icon': 'fa-tint', 'key': 'fuel',
                           'title': 'Dépense de carburant inhabituelle',
                           'sub': '+%d %% par rapport à la moyenne des mois précédents' % round(
                               100 * (cur['fuel_amount'] / (sum(hist) / len(hist)) - 1))})

        # --- derniers rapports
        recent = []
        for r in Rep.search([], order='year desc, month desc, id desc', limit=5):
            recent.append({'id': r.id, 'name': r.name, 'state': r.state, 'progress': round(r.progress),
                           'responsible': r.responsible_name or ''})

        # --- fil d'activités (les plus récents, tous modèles confondus)
        feed = []
        site_name = lambda rec, f='site': dict(rec._fields[f].selection).get(rec[f], '') if rec[f] else ''
        for t in Trip.search(sd('loading_site'), order='create_date desc', limit=4):
            feed.append({'when': t.create_date, 'color': 'blue', 'title': 'Chargement enregistré – %s' % t.vehicle_id.name,
                         'sub': site_name(t, 'loading_site')})
        for f in Fuel.search(sd(), order='create_date desc', limit=4):
            feed.append({'when': f.create_date, 'color': 'red', 'title': 'Dépense carburant – %s L' % ('{:,.0f}'.format(f.liters).replace(',', ' ')),
                         'sub': '%s – %s' % (f.vehicle_id.name, site_name(f))})
        for m_ in Maint.search(sd(), order='create_date desc', limit=4):
            feed.append({'when': m_.create_date, 'color': 'orange', 'title': 'Entretien – %s' % m_.vehicle_id.name,
                         'sub': '%s – %s' % (m_.name, site_name(m_))})
        for d_ in Drv.search(sd(), order='create_date desc', limit=3):
            feed.append({'when': d_.create_date, 'color': 'green', 'title': 'Chauffeur – %s' % d_.name,
                         'sub': 'Ressources humaines'})
        for i_ in Inv.search(sd(), order='create_date desc', limit=3):
            feed.append({'when': i_.create_date, 'color': 'yellow', 'title': 'Facture enregistrée – %s' % i_.supplier_id.name,
                         'sub': 'Finances'})
        feed.sort(key=lambda x: x['when'], reverse=True)
        feed = [dict(x, when=x['when'].isoformat() + 'Z') for x in feed[:6]]

        return {
            'user': {'name': E.user.name, 'is_admin': is_admin,
                     'can_write': E.user.has_group('saf_management.group_saf_user')},
            'period': {'month': month, 'year': year, 'label': '%s %d' % (MONTH_NAMES[month], year)},
            'site': site or '',
            'sites': [{'key': k, 'name': n} for k, n in SITES],
            'kpi': {
                'vehicles_total': sum(fleet.values()),
                'vehicles_active': fleet['active'],
                'vehicles_immobilised': fleet['immobilised'],
                'drivers_active': drivers['active'],
                'drivers_bench': drivers['bench'],
                'trips': cur['trips'], 'trips_prev': prev['trips'],
                'unloaded': cur['unloaded'], 'crossed': cur['crossed'],
                'fuel_amount': cur['fuel_amount'], 'fuel_amount_prev': prev['fuel_amount'],
                'fuel_liters': cur['fuel_liters'], 'fuel_liters_prev': prev['fuel_liters'],
                'maintenance': cur['maintenance'], 'maintenance_prev': prev['maintenance'],
                'tires': cur['tires'], 'tires_prev': prev['tires'],
                'expenses': expenses, 'expenses_prev': expenses_prev,
                'revenue': cur['revenue'], 'revenue_prev': prev['revenue'],
                'unpaid': unpaid_total,
                'cash': cash.cash_balance if cash else 0.0,
                'bank': cash.bank_balance if cash else 0.0,
                'cash_total': cash.total if cash else 0.0,
                'stock_alerts': stock_alerts,
                'reports_pending': pending,
                'reports_validated_year': Rep.search_count([('state', '=', 'validated'), ('year', '=', year)]),
                'last_report': last.name if last else '',
                'last_revenue': last.revenue if last else 0.0,
                'last_charges': last.charges if last else 0.0,
                'last_result': last.result if last else 0.0,
            },
            'trend': trend,
            'finance': finance,
            'fleet': fleet,
            'drivers': drivers,
            'by_site': cur['by_site'],
            'unpaid_chart': unpaid_chart,
            'alerts': alerts,
            'recent': recent,
            'feed': feed,
        }
