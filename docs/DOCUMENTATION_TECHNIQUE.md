# Documentation technique — saf_management (Odoo 19.0)

## 1. Architecture
```
addons/saf_management/
├── __manifest__.py              dépend de base + mail
├── models/
│   ├── saf_common.py            constantes (sites, mois, catégories)
│   ├── saf_vehicle.py           saf.vehicle (camions)
│   ├── saf_driver.py            saf.driver (chauffeurs)
│   ├── saf_supplier.py          saf.supplier
│   ├── saf_operation.py         saf.trip, saf.voucher, saf.fuel, saf.maintenance,
│   │                            saf.tire.usage, saf.stock.item, saf.incident
│   ├── saf_finance.py           saf.invoice, saf.cash.position
│   ├── saf_indicator.py         saf.indicator (catalogue des 51 lignes)
│   ├── saf_report.py            saf.report (rapport mensuel, workflow, calculs auto)
│   ├── saf_report_line.py       saf.report.line (une ligne par indicateur)
│   ├── saf_dashboard.py         saf.dashboard (TransientModel, cartes)
│   └── res_users.py             helper saf_is_admin()
├── wizard/saf_report_wizard.py  assistants : création de rapport (mois/année), refus
├── controllers/main.py          GET /saf/report/<id>/xlsx (xlsxwriter)
├── security/                    groupes, ACL (ir.model.access.csv), règles d'enregistrement
├── data/                        séquences, indicator_data.xml (généré)
├── views/ report/               vues XML, menus, rapport QWeb PDF
├── demo/saf_demo.xml            données fictives [DEMO]
├── static/                      logo, icône, thème SCSS, composants OWL (tableau de bord, barre latérale)
└── tests/test_saf.py            29 tests
```

## 2. Modèle de données (résumé)
- `saf.report` (1) — (51) `saf.report.line` — (1) `saf.indicator`. Unicité `(month, year, company)` et `(report, indicator)`.
- `saf.vehicle` ← `saf.trip`, `saf.fuel`, `saf.maintenance`, `saf.tire.usage`, `saf.voucher`, `saf.incident` ; `saf.vehicle.driver_id` → `saf.driver`.
- `saf.supplier` ← `saf.invoice` (`supplier_kind` stocké pour les agrégats) ; `saf.maintenance.supplier_id`.
- Les indicateurs calculables ont une clé technique `key` ; `saf.report._auto_values()` associe chaque clé à une requête sur les opérations.

## 3. Sécurité
Groupes (`res.groups.privilege` « SAF Management », Odoo 19) : `group_saf_consult` ⊂ `group_saf_user` ⊂ `group_saf_admin` (héritage `implied_ids`).
- **ACL** : consultation = lecture ; responsable = CRUD sur les opérations, lecture du catalogue ; admin = tout.
- **Règles d'enregistrement** (`saf_rules.xml`) sur `saf.report` et `saf.report.line` :
  consultation → rapports validés uniquement ; responsable → lecture de ses rapports + validés, écriture sur ses rapports en brouillon/refusé ; admin → tout.
- **Verrouillage applicatif** (défense en profondeur, indépendant des règles) :
  `saf.report.write` refuse toute écriture sur un rapport validé (et sur un rapport soumis pour un non-admin) ;
  `saf.report.line.write/create/unlink` contrôlent le statut, interdisent la modification des lignes dérivées
  et la création/suppression manuelle ; la suppression d'un rapport soumis/validé est refusée.
  Le contexte `saf_internal` n'est utilisé que par le code du module (workflow, calculs).
- Les transitions (`action_submit`…) vérifient l'identité (propriétaire ou admin) puis écrivent en `sudo()` car les règles d'écriture vérifient aussi l'état *après* modification.

## 4. Workflow et notifications
`draft → submitted → validated` ; `submitted → refused → submitted` ; `validated/submitted/refused → draft` (admin).
Chatter + suivi des champs (`mail.thread`). À la soumission : `mail.activity` « À faire » pour chaque administrateur ;
à la validation/refus : message au responsable (+ activité de correction en cas de refus).

## 5. Calculs automatiques
| Mécanisme | Détail |
|---|---|
| `action_compute_auto` | remplit les lignes dont `indicator.can_auto` est vrai, marque `answered` |
| Dérivés | n° 17 = n° 14+15+16 ; n° 50 = n° 49 − n° 48 (`_recompute_derived`, relancé à chaque saisie) |
| Champs `answered` | distingue « 0 saisi » de « non renseigné » (contrôle des champs obligatoires) |
| Sémantique « à date » | effectifs, stocks, impayés, camions immobilisés = état au moment du calcul |

## 6. Exports
- **PDF** : `ir.actions.report` QWeb `saf_management.report_saf_report_document` (A4, par catégorie, anomalies, signatures).
- **Excel** : contrôleur HTTP `auth='user'`, contrôle `check_access('read')` (donc les règles de lecture s'appliquent), 2 feuilles.
- Export natif Odoo (liste → Exporter) disponible sur toutes les listes.

## 7. Catalogue des indicateurs
`tools/generate_indicators.py` régénère `data/indicator_data.xml` ; il contient les libellés d'origine **non modifiés**
(`label_original`), un libellé de travail dynamique (`{period}`, `{end}`, `{month_label}`) et les notes d'anomalie.
Le fichier est en `noupdate="1"` : après modification du générateur, mettre à jour les enregistrements via l'interface
(Configuration → Catalogue) ou réinstaller sur une base de test.

## 7 bis. Interface (thème « Dark Premium Corporate »)
Aucun code source d'Odoo n'est modifié : tout passe par les mécanismes officiels (assets, registre OWL).
| Élément | Fichier | Rôle |
|---|---|---|
| Tableau de bord | `static/src/dashboard/saf_dashboard.{js,xml}` | Action cliente OWL `saf_management.dashboard` ; données via `saf.dashboard.get_data(mois, année, site)` ; graphiques Chart.js (bundle natif `web.chartjs_lib`) ; compteurs animés ; filtres mois / année / site |
| Barre latérale | `static/src/dashboard/saf_sidebar.{js,xml}` | Composant enregistré dans `main_components` ; lit l'arbre du menu SAF via le service `menu` ; suit l'action ouverte (entrée active orange) ; n'apparaît que dans l'application SAF |
| Thème | `static/src/scss/saf.scss` | Palette officielle ; barre supérieure bleu nuit ; classe `body.o_saf_theme` posée uniquement quand l'application SAF est active (les autres applications Odoo ne sont pas affectées) ; responsive (barre latérale masquée sous 992 px, menu natif conservé) |
| Données | `models/saf_dashboard.py` | Modèle abstrait ; calcul avec les droits de l'utilisateur ; aucune valeur inventée |
Alertes produites : camions immobilisés, stocks sous le seuil, factures impayées, rapports en attente / en retard,
dépense de carburant inhabituelle (seulement si ≥ 3 mois d'historique non nuls : > 1,5 × la moyenne).

## 8. Compatibilité Odoo 19 (points d'attention)
`<list>` (plus de `<tree>`), `invisible="expr"` (plus de `attrs`), `models.Constraint`, `res.users.group_ids`,
`res.groups.privilege`, `<chatter/>`.

## 9. Limites connues
- Une seule société par rapport ; pas de règles multi-société avancées.
- Impayés/stocks « à date » = état courant (pas d'historisation des soldes).
- Charges (n° 48) et salaires (n° 47) en saisie manuelle.
- Pas de rappel automatique (cron) avant l'échéance du 1er du mois à 18h : le rapport affiche seulement l'état « en retard ».
