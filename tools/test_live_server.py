# -*- coding: utf-8 -*-
"""Test de bout en bout sur un serveur Odoo réellement lancé (JSON-RPC + HTTP).

Usage : python tools/test_live_server.py [url] [base] [login] [mot_de_passe]
Vérifie : chargement de toutes les vues, création d'un rapport via l'assistant,
saisie, soumission, validation, verrouillage, PDF (wkhtmltopdf) et Excel.
"""
import io
import sys
import requests

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8069'
DB = sys.argv[2] if len(sys.argv) > 2 else 'saf_test'
LOGIN = sys.argv[3] if len(sys.argv) > 3 else 'admin'
PWD = sys.argv[4] if len(sys.argv) > 4 else 'admin'

s = requests.Session()
results = []


def check(name, ok, detail=''):
    results.append((name, ok, detail))
    print(('[OK]   ' if ok else '[ECHEC]') + ' ' + name + (' — ' + detail if detail and not ok else ''))


def rpc(model, method, args=None, kwargs=None):
    r = s.post(URL + '/web/dataset/call_kw/%s/%s' % (model, method), json={
        'jsonrpc': '2.0', 'method': 'call',
        'params': {'model': model, 'method': method, 'args': args or [], 'kwargs': kwargs or {}}})
    data = r.json()
    if 'error' in data:
        raise RuntimeError(data['error']['data']['message'])
    return data['result']


r = s.post(URL + '/web/session/authenticate', json={
    'jsonrpc': '2.0', 'params': {'db': DB, 'login': LOGIN, 'password': PWD}})
uid = r.json().get('result', {}).get('uid')
check('Connexion', bool(uid), str(r.text[:200]))

# 1. Toutes les actions de l'application chargent leurs vues sans erreur
xmlids = ['action_saf_vehicle', 'action_saf_driver', 'action_saf_trip', 'action_saf_voucher',
          'action_saf_fuel', 'action_saf_maintenance', 'action_saf_tire_usage', 'action_saf_stock',
          'action_saf_supplier', 'action_saf_invoice', 'action_saf_cash', 'action_saf_incident',
          'action_saf_indicator', 'action_saf_report', 'action_saf_report_analysis',
          'action_saf_report_line_analysis', 'action_saf_report_line_entry', 'action_saf_report_create_wizard']
for x in xmlids:
    try:
        act = rpc('ir.actions.act_window', 'search_read',
                  [[('id', '=', rpc('ir.model.data', 'check_object_reference', ['saf_management', x])[1])]],
                  {'fields': ['res_model', 'view_mode', 'view_id']})[0]
        views = [(False, v if v != 'list' else 'list') for v in act['view_mode'].split(',')]
        rpc(act['res_model'], 'get_views', [views], {'options': {'toolbar': True, 'load_filters': True}})
        check('Vues chargées : ' + x, True)
    except Exception as e:  # noqa
        check('Vues chargées : ' + x, False, str(e)[:300])

# 2. Tableau de bord (données du composant OWL)
try:
    d = rpc('saf.dashboard', 'get_data', [11, 2026])
    check('Tableau de bord (données)', d['kpi']['vehicles_total'] >= 3 and len(d['trend']['labels']) == 6, str(d['kpi'])[:200])
    act = rpc('ir.actions.client', 'search_read', [[('tag', '=', 'saf_management.dashboard')]], {'fields': ['name']})
    check('Action cliente du tableau de bord déclarée', len(act) == 1)
except Exception as e:  # noqa
    check('Tableau de bord (données)', False, str(e)[:300])

# 3. Création d'un rapport via l'assistant (mois précédent avec données démo)
from datetime import date
today = date.today()
m, y = (today.month - 1, today.year) if today.month > 1 else (12, today.year - 1)
# Nettoyage : rapport créé par un précédent passage de ce test (rejouable)
old = rpc('saf.report', 'search_read', [[('month', '=', str(m)), ('year', '=', y), ('responsible_name', '=', 'Test Live')]], {'fields': ['id']})
for o in old:
    rpc('saf.report', 'action_reset_draft', [[o['id']]])
    rpc('saf.report', 'unlink', [[o['id']]])
try:
    wiz = rpc('saf.report.create.wizard', 'create', [{'month': str(m), 'year': y, 'responsible_name': 'Test Live'}])
    act = rpc('saf.report.create.wizard', 'action_create', [[wiz]])
    rid = act['res_id']
    rep = rpc('saf.report', 'read', [[rid], ['state', 'line_count', 'answered_count', 'revenue']])[0]
    check('Création du rapport + pré-remplissage', rep['state'] == 'draft' and rep['line_count'] == 51 and rep['answered_count'] > 20, str(rep))
except Exception as e:  # noqa
    check('Création du rapport + pré-remplissage', False, str(e)[:300])
    sys.exit(1)

# 4. Saisie manuelle des indicateurs non calculables, puis soumission
try:
    lines = rpc('saf.report.line', 'search_read', [[('report_id', '=', rid), ('key', 'in', ['charges', 'salaries'])]], {'fields': ['key']})
    for l in lines:
        rpc('saf.report.line', 'write', [[l['id']], {'value': 1000000 if l['key'] == 'charges' else 400000}])
    rpc('saf.report', 'action_confirm_zeros', [[rid]])
    rpc('saf.report', 'action_submit', [[rid]])
    check('Saisie + soumission', rpc('saf.report', 'read', [[rid], ['state']])[0]['state'] == 'submitted')
    rpc('saf.report', 'action_validate', [[rid]])
    rep = rpc('saf.report', 'read', [[rid], ['state', 'revenue', 'charges', 'result']])[0]
    check('Validation administrateur', rep['state'] == 'validated', str(rep))
    check('Résultat = CA − charges', abs(rep['result'] - (rep['revenue'] - rep['charges'])) < 0.01, str(rep))
except Exception as e:  # noqa
    check('Saisie / soumission / validation', False, str(e)[:300])

# 5. Verrouillage après validation
try:
    rpc('saf.report', 'write', [[rid], {'responsible_name': 'Pirate'}])
    check('Rapport validé protégé', False, "écriture acceptée !")
except RuntimeError as e:
    check('Rapport validé protégé', 'VALIDÉ' in str(e), str(e)[:200])

# 6. PDF réel (wkhtmltopdf) et Excel réel
pdf = s.get('%s/report/pdf/saf_management.report_saf_report_document/%d' % (URL, rid))
check('PDF généré (wkhtmltopdf)', pdf.status_code == 200 and pdf.content.startswith(b'%PDF') and len(pdf.content) > 5000,
      'HTTP %s, %d octets' % (pdf.status_code, len(pdf.content)))
open('/home/claude/rapport_test.pdf', 'wb').write(pdf.content)
xl = s.get('%s/saf/report/%d/xlsx' % (URL, rid))
ok = xl.status_code == 200 and 'spreadsheetml' in xl.headers.get('Content-Type', '')
check('Excel généré', ok, 'HTTP %s' % xl.status_code)
if ok:
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(xl.content))
    check('Excel : 2 feuilles, 51 lignes d\'indicateurs', wb.sheetnames == ['Rapport mensuel', 'Anomalies du document']
          and sum(1 for r in wb['Rapport mensuel'].iter_rows(min_row=8, values_only=True) if isinstance(r[0], int)) == 51)
    open('/home/claude/rapport_test.xlsx', 'wb').write(xl.content)

# 7. Pages web du client (assets) accessibles
check('Client web /odoo accessible', s.get(URL + '/odoo').status_code == 200)

fails = [r for r in results if not r[1]]
print('\n%d vérification(s), %d échec(s)' % (len(results), len(fails)))
sys.exit(1 if fails else 0)
