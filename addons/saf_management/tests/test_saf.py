# -*- coding: utf-8 -*-
from datetime import date

from odoo import Command
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import HttpCase, TransactionCase, tagged


class SafCommon(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        g = lambda x: cls.env.ref('saf_management.' + x).id
        cls.u_admin = Users.create({'name': 'T Admin', 'login': 't_admin', 'group_ids': [Command.set([g('group_saf_admin')])]})
        cls.u_resp = Users.create({'name': 'T Resp', 'login': 't_resp', 'group_ids': [Command.set([g('group_saf_user')])]})
        cls.u_resp2 = Users.create({'name': 'T Resp2', 'login': 't_resp2', 'group_ids': [Command.set([g('group_saf_user')])]})
        cls.u_cons = Users.create({'name': 'T Cons', 'login': 't_cons', 'group_ids': [Command.set([g('group_saf_consult')])]})
        # Période d'essai éloignée des données de démo
        cls.YEAR, cls.MONTH = 2025, '3'
        cls.veh = cls.env['saf.vehicle'].create({'name': 'TEST-001', 'brand': 'mercedes'})
        cls.veh2 = cls.env['saf.vehicle'].create({'name': 'TEST-002', 'brand': 'sinotruk'})

    def _new_report(self, user=None, month=None, year=None):
        Rep = self.env['saf.report'].with_user(user or self.u_resp)
        return Rep.create({'month': month or self.MONTH, 'year': year or self.YEAR,
                           'responsible_name': 'Test'})

    def assertBlocked(self, func, *args, **kwargs):
        """L'opération doit être refusée (UserError de verrouillage ou AccessError de droits)."""
        try:
            with self.env.cr.savepoint():
                func(*args, **kwargs)
        except (UserError, AccessError):
            return
        self.fail("L'opération aurait dû être refusée.")

    def _fill_all(self, report):
        report.action_confirm_zeros()


@tagged('post_install', '-at_install', 'saf')
class TestCatalog(SafCommon):

    def test_catalog_complete(self):
        inds = self.env['saf.indicator'].search([])
        self.assertEqual(len(inds), 51, "51 lignes (50 numéros + doublon n°35)")
        self.assertEqual(len(inds.filtered(lambda i: i.number == 35)), 2, "Doublon n°35 conservé")
        self.assertEqual(set(range(1, 51)), set(inds.mapped('number')), "Numéros 1 à 50 tous présents")

    def test_anomalies_flagged(self):
        flagged = self.env['saf.indicator'].search([('anomaly_note', 'ilike', '31 novembre')])
        self.assertEqual(set(flagged.mapped('number')), {25, 33})
        dup = self.env['saf.indicator'].search([('number', '=', 35)])
        self.assertTrue(all('DOUBLE' in (i.anomaly_note or '') for i in dup))

    def test_original_labels_untouched(self):
        ind = self.env['saf.indicator'].search([('number', '=', 4)])
        self.assertIn('entretient', ind.label_original)  # faute d'origine conservée


@tagged('post_install', '-at_install', 'saf')
class TestReport(SafCommon):

    def test_create_generates_lines_and_period(self):
        rep = self._new_report()
        self.assertEqual(len(rep.line_ids), 51)
        self.assertEqual(rep.date_from, date(2025, 3, 1))
        self.assertEqual(rep.date_to, date(2025, 3, 31))
        self.assertIn('31 mars 2025', rep.line_ids.filtered(lambda l: l.number == 1).name)

    def test_february_leap_year(self):
        rep = self._new_report(month='2', year=2028)
        self.assertEqual(rep.date_to, date(2028, 2, 29))

    def test_unique_period(self):
        self._new_report()
        with self.assertRaises(Exception):
            with self.env.cr.savepoint():
                self._new_report()

    def test_auto_compute(self):
        E = self.env
        E['saf.trip'].create({'vehicle_id': self.veh.id, 'client': 'socodifa', 'loading_site': 'abidjan',
                              'load_date': '2025-03-05', 'crossed_border': True, 'unloaded': True, 'revenue': 1000})
        E['saf.trip'].create({'vehicle_id': self.veh2.id, 'client': 'saf', 'loading_site': 'abidjan',
                              'load_date': '2025-03-06', 'revenue': 500})
        E['saf.trip'].create({'vehicle_id': self.veh2.id, 'client': 'saf', 'loading_site': 'abidjan',
                              'load_date': '2025-04-01'})  # hors période
        E['saf.fuel'].create({'vehicle_id': self.veh.id, 'site': 'abidjan', 'date': '2025-03-07',
                              'liters': 100, 'amount': 90000})
        E['saf.maintenance'].create({'name': 'V', 'vehicle_id': self.veh.id, 'site': 'bobo', 'kind': 'oil_change',
                                     'date': '2025-03-08', 'cost': 5000})
        E['saf.tire.usage'].create({'vehicle_id': self.veh.id, 'site': 'ouaga', 'quantity': 2, 'date': '2025-03-09'})
        E['saf.tire.usage'].create({'vehicle_id': self.veh.id, 'site': 'bobo', 'quantity': 3, 'date': '2025-03-09'})
        E['saf.tire.usage'].create({'vehicle_id': self.veh.id, 'site': 'abidjan', 'quantity': 1, 'date': '2025-03-09'})
        E['saf.cash.position'].create({'date': '2025-03-31 19:00:00', 'cash_balance': 10, 'bank_balance': 20})
        rep = self._new_report()
        rep.action_compute_auto()
        val = {l.key: l for l in rep.line_ids}
        self.assertEqual(val['trucks_loaded_abj'].value, 2)
        self.assertEqual(val['trucks_loaded_socodifa'].value, 1)
        self.assertEqual(val['crossed_border'].value, 1)
        self.assertEqual(val['not_crossed'].value, 1)
        self.assertEqual(val['trucks_unloaded'].value, 1)
        self.assertEqual(val['fuel_amount_abj'].value, 90000)
        self.assertEqual(val['maint_bobo'].value, 5000)
        self.assertEqual(val['oil_changes'].value, 1)       # Mercedes
        self.assertEqual(val['oil_changes'].value_2, 0)     # Sinotruk
        self.assertEqual((val['cash_bank'].value, val['cash_bank'].value_2), (10, 20))
        self.assertEqual(val['revenue'].value, 1500)
        # n°17 = 14 + 15 + 16
        self.assertEqual(val['tires_total'].value, 6)
        self.assertTrue(val['tires_total'].answered)

    def test_derived_result(self):
        rep = self._new_report()
        L = {l.key: l for l in rep.line_ids}
        L['revenue'].write({'value': 1000})
        L['charges'].write({'value': 400})
        self.assertEqual(L['result'].value, 600)
        self.assertEqual(rep.result, 600)
        with self.assertRaises(UserError):  # dérivé non modifiable à la main
            L['result'].write({'value': 1})

    def test_required_blocks_submit(self):
        rep = self._new_report()
        with self.assertRaises(UserError):
            rep.action_submit()

    def test_manual_line_creation_forbidden(self):
        rep = self._new_report()
        with self.assertRaises(UserError):
            self.env['saf.report.line'].with_user(self.u_resp).create(
                {'report_id': rep.id, 'indicator_id': self.env['saf.indicator'].search([], limit=1).id})

    def test_is_late_searchable(self):
        old = self._new_report(month='1', year=2025)   # fin de période très dépassée
        late = self.env['saf.report'].search([('is_late', '=', True)])
        self.assertIn(old, late)
        not_late = self.env['saf.report'].search([('is_late', '=', False)])
        self.assertNotIn(old, not_late)

    def test_year_constraint(self):
        with self.assertRaises(ValidationError):
            self.env['saf.report'].create({'month': '1', 'year': 1800, 'responsible_name': 'x'})


@tagged('post_install', '-at_install', 'saf')
class TestWorkflowAndSecurity(SafCommon):

    def _submitted(self):
        rep = self._new_report()
        self._fill_all(rep)
        rep.action_submit()
        return rep

    def test_full_workflow(self):
        rep = self._new_report()
        self.assertEqual(rep.state, 'draft')
        # modification en brouillon
        line = rep.line_ids.filtered(lambda l: l.key == 'accidents')
        line.write({'value': 3})
        self.assertTrue(line.answered)
        self._fill_all(rep)
        rep.action_submit()
        self.assertEqual(rep.state, 'submitted')
        self.assertTrue(rep.submitted_date)
        # une activité de validation est créée pour les administrateurs
        self.assertTrue(rep.activity_ids.filtered(lambda a: a.user_id == self.u_admin))
        rep.with_user(self.u_admin).action_validate()
        self.assertEqual(rep.state, 'validated')
        self.assertEqual(rep.validated_by, self.u_admin)

    def test_validated_is_locked(self):
        rep = self._submitted()
        rep.with_user(self.u_admin).action_validate()
        with self.assertRaises(UserError):
            rep.with_user(self.u_admin).write({'responsible_name': 'Autre'})
        line = rep.line_ids.filtered(lambda l: l.key == 'accidents')
        self.assertBlocked(line.with_user(self.u_admin).write, {'value': 99})
        self.assertBlocked(line.with_user(self.u_resp).write, {'value': 99})
        with self.assertRaises(UserError):
            rep.with_user(self.u_admin).unlink()
        # remise en brouillon explicite par un administrateur
        rep.with_user(self.u_admin).action_reset_draft()
        rep.with_user(self.u_admin).write({'responsible_name': 'Corrigé'})
        self.assertEqual(rep.responsible_name, 'Corrigé')

    def test_only_admin_validates(self):
        rep = self._submitted()
        with self.assertRaises(UserError):
            rep.with_user(self.u_resp).action_validate()

    def test_refuse_and_resubmit(self):
        rep = self._submitted()
        rep.with_user(self.u_admin).action_refuse('Montant carburant à revoir')
        self.assertEqual(rep.state, 'refused')
        self.assertEqual(rep.refusal_reason, 'Montant carburant à revoir')
        rep.line_ids.filtered(lambda l: l.key == 'fuel_amount_abj').write({'value': 5})
        rep.action_submit()
        self.assertEqual(rep.state, 'submitted')

    def test_submitted_not_editable_by_responsable(self):
        rep = self._submitted()
        line = rep.line_ids.filtered(lambda l: l.key == 'accidents')
        self.assertBlocked(line.with_user(self.u_resp).write, {'value': 5})

    def test_other_responsable_cannot_edit(self):
        rep = self._new_report()
        line = rep.line_ids.filtered(lambda l: l.key == 'accidents')
        self.assertBlocked(line.with_user(self.u_resp2).write, {'value': 5})

    def test_consultation_visibility(self):
        draft = self._new_report(month='1')
        valid = self._new_report(month='2')
        self._fill_all(valid)
        valid.action_submit()
        valid.with_user(self.u_admin).action_validate()
        visible = self.env['saf.report'].with_user(self.u_cons).search([])
        self.assertIn(valid, visible)
        self.assertNotIn(draft, visible)
        self.assertBlocked(valid.with_user(self.u_cons).write, {'notes': 'x'})
        self.assertBlocked(self.env['saf.report'].with_user(self.u_cons).create,
                           {'month': '5', 'year': 2025, 'responsible_name': 'x'})

    def test_model_level_rights(self):
        Veh = self.env['saf.vehicle']
        Veh.with_user(self.u_resp).create({'name': 'R-1'})          # responsable : écriture OK
        with self.assertRaises(AccessError):
            Veh.with_user(self.u_cons).create({'name': 'C-1'})      # consultation : lecture seule
        self.assertTrue(Veh.with_user(self.u_cons).search([('name', '=', 'TEST-001')]))
        with self.assertRaises(AccessError):                        # catalogue : admin seulement
            self.env['saf.indicator'].with_user(self.u_resp).search([], limit=1).write({'label': 'x'})
        self.env['saf.indicator'].with_user(self.u_admin).search([], limit=1).write({'required': True})

    def test_wizard_create(self):
        wiz = self.env['saf.report.create.wizard'].with_user(self.u_resp).create(
            {'month': '7', 'year': 2025, 'responsible_name': 'Wiz'})
        act = wiz.action_create()
        rep = self.env['saf.report'].browse(act['res_id'])
        self.assertEqual(len(rep.line_ids), 51)
        wiz2 = self.env['saf.report.create.wizard'].with_user(self.u_resp).create(
            {'month': '7', 'year': 2025, 'responsible_name': 'Wiz'})
        with self.assertRaises(UserError):
            wiz2.action_create()


@tagged('post_install', '-at_install', 'saf')
class TestRelations(SafCommon):

    def test_vehicle_links_and_counts(self):
        E = self.env
        E['saf.trip'].create({'vehicle_id': self.veh.id, 'load_date': '2025-03-05'})
        E['saf.fuel'].create({'vehicle_id': self.veh.id, 'date': '2025-03-05', 'amount': 100, 'liters': 10})
        E['saf.maintenance'].create({'name': 'X', 'vehicle_id': self.veh.id, 'cost': 50})
        self.veh.invalidate_recordset()
        self.assertEqual((self.veh.trip_count, self.veh.fuel_count, self.veh.maintenance_count), (1, 1, 1))
        self.assertEqual((self.veh.fuel_total, self.veh.maintenance_total), (100, 50))
        self.assertEqual(self.veh.action_view_trips()['res_model'], 'saf.trip')

    def test_trip_sequence_and_state(self):
        t = self.env['saf.trip'].create({'vehicle_id': self.veh.id})
        self.assertTrue(t.name.startswith('VOY/'))
        self.assertEqual(t.state, 'loaded')
        t.crossed_border = True
        self.assertEqual(t.state, 'crossed')
        t.unloaded = True
        self.assertEqual(t.state, 'unloaded')

    def test_invoice_payment_states(self):
        sup = self.env['saf.supplier'].create({'name': 'F', 'kind': 'sonabhy'})
        inv = self.env['saf.invoice'].create({'name': 'F1', 'supplier_id': sup.id, 'amount': 1000})
        self.assertEqual((inv.state, inv.residual), ('unpaid', 1000))
        inv.paid_amount = 400
        self.assertEqual((inv.state, inv.residual), ('partial', 600))
        inv.paid_amount = 1000
        self.assertEqual(inv.state, 'paid')
        self.assertEqual(sup.invoice_count, 1)

    def test_dashboard_site_filter_and_feed(self):
        E = self.env
        E['saf.trip'].create({'vehicle_id': self.veh.id, 'loading_site': 'abidjan', 'load_date': '2025-03-05', 'revenue': 100})
        E['saf.trip'].create({'vehicle_id': self.veh2.id, 'loading_site': 'ouaga', 'load_date': '2025-03-06', 'revenue': 50})
        E['saf.fuel'].create({'vehicle_id': self.veh.id, 'site': 'abidjan', 'date': '2025-03-07', 'liters': 10, 'amount': 900})
        E['saf.fuel'].create({'vehicle_id': self.veh2.id, 'site': 'ouaga', 'date': '2025-03-07', 'liters': 20, 'amount': 1800})
        E['saf.tire.usage'].create({'vehicle_id': self.veh.id, 'site': 'abidjan', 'quantity': 4, 'date': '2025-03-08'})
        Dash = E['saf.dashboard'].with_user(self.u_resp)
        allsites = Dash.get_data(3, 2025)
        abj = Dash.get_data(3, 2025, 'abidjan')
        self.assertEqual(allsites['kpi']['trips'], 2)
        self.assertEqual(abj['kpi']['trips'], 1)
        self.assertEqual(allsites['kpi']['fuel_liters'], 30)
        self.assertEqual(abj['kpi']['fuel_liters'], 10)
        self.assertEqual(abj['kpi']['tires'], 4)
        self.assertEqual(abj['kpi']['expenses'], 900)               # carburant + entretien
        self.assertEqual(abj['site'], 'abidjan')
        self.assertEqual(Dash.get_data(3, 2025, 'site_inconnu')['site'], '')   # site invalide ignoré
        self.assertTrue(allsites['feed'])                            # fil d'activités alimenté
        self.assertEqual(len(allsites['trend']['revenue']), 6)

    def test_stock_alert_and_dashboard(self):
        self.env['saf.stock.item'].create({'name': 'P', 'kind': 'part', 'site': 'ouaga', 'quantity': 1, 'min_quantity': 5})
        data = self.env['saf.dashboard'].with_user(self.u_resp).get_data(3, 2025)
        self.assertGreaterEqual(data['kpi']['stock_alerts'], 1)
        self.assertGreaterEqual(data['kpi']['vehicles_total'], 2)
        self.assertEqual(len(data['trend']['labels']), 6)
        self.assertEqual(data['period']['label'], 'Mars 2025')
        self.assertTrue(any(a['key'] == 'stock' for a in data['alerts']))
        # profil Consultation : aucune donnée de rapport non validé n'est exposée
        cons = self.env['saf.dashboard'].with_user(self.u_cons).get_data()
        self.assertFalse(cons['user']['can_write'])
        self.assertEqual(cons['kpi']['reports_pending'], 0)


@tagged('post_install', '-at_install', 'saf')
class TestPdf(SafCommon):

    def test_pdf_template_renders(self):
        rep = self._new_report()
        self._fill_all(rep)
        report = self.env.ref('saf_management.action_report_saf_report')
        html = report._render_qweb_html(report.report_name, rep.ids)[0]
        self.assertIn(b'Questionnaire de fin de mois', html)
        self.assertIn('mars 2025'.encode(), html)
        # Le binaire PDF (wkhtmltopdf) est testé sur serveur réel : tools/test_live_server.py
        self.assertTrue(report.report_name)


@tagged('post_install', '-at_install', 'saf')
class TestExcel(HttpCase):

    def test_xlsx_export(self):
        import io
        import openpyxl
        rep = self.env['saf.report'].create({'month': '4', 'year': 2025, 'responsible_name': 'Xl'})
        rep.line_ids.filtered(lambda l: l.key == 'accidents').write({'value': 7})
        self.authenticate('admin', 'admin')
        res = self.url_open('/saf/report/%d/xlsx' % rep.id)
        self.assertEqual(res.status_code, 200)
        self.assertIn('spreadsheetml', res.headers.get('Content-Type', ''))
        wb = openpyxl.load_workbook(io.BytesIO(res.content))
        self.assertEqual(wb.sheetnames, ['Rapport mensuel', 'Anomalies du document'])
        ws = wb['Rapport mensuel']
        found = [r for r in ws.iter_rows(values_only=True) if r[2] == 7]
        self.assertTrue(found, "La valeur saisie doit se retrouver dans l'export")
        rows_anom = list(wb['Anomalies du document'].iter_rows(values_only=True))
        self.assertGreaterEqual(len(rows_anom), 6)  # en-tête + anomalies

    def test_xlsx_requires_login(self):
        rep = self.env['saf.report'].create({'month': '5', 'year': 2025, 'responsible_name': 'Xl'})
        res = self.url_open('/saf/report/%d/xlsx' % rep.id)
        self.assertNotIn('spreadsheetml', res.headers.get('Content-Type', ''))
