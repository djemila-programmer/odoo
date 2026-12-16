# Documentation technique — `saf_management`

## Chargement par Odoo

Le manifeste charge `security/security.xml`, `security/ir.model.access.csv`, `data/sites.xml`, `views/saf_views.xml`, `views/menu.xml` et les trois actifs du tableau de bord/thème. L'initialisation Python importe uniquement `models/saf_models.py`.

Les autres sources retirées du dépôt n'étaient importées ni par les fichiers `__init__.py` ni par le manifeste; elles ciblaient une ancienne série de modèles incompatible avec l'application actuellement installée.

## Modèles et relations

`models/saf_models.py` définit les modèles SAF : sites, véhicules, chauffeurs, voyages, chargements, carburant, maintenance, articles et mouvements de stock, accidents, événements RH, écritures financières, factures, rapports mensuels et indicateurs.

- Un site regroupe les véhicules, chauffeurs et opérations.
- Un véhicule et un chauffeur sont reliés aux voyages; les opérations de maintenance et incidents se rattachent aux véhicules.
- Un rapport contient ses lignes d'indicateurs; chaque rapport couvre une période et peut être limité à plusieurs sites.
- `sale.order` est étendu pour relier les voyages; `purchase.order` pour relier carburant, maintenance et mouvements de stock.
- `account.move` est étendu pour relier les factures SAF et les voyages. Le type de pièce comptable est contrôlé à la création d'une facture SAF liée.

Ces champs établissent des liens. Ils ne créent ni ne valident automatiquement les pièces commerciales, de stock ou comptables.

## Rapport mensuel

`saf.monthly.report.action_generate()` calcule les indicateurs à partir des enregistrements SAF et des factures comptabilisées liées. Le questionnaire fournit 50 numéros mais 51 lignes, car le n° 35 apparaît deux fois; les deux lignes conservent le code `35`. Le CA porte le code `49`, et le résultat (CA moins charges) le code `50`.

Les rapports ont deux états : brouillon et validé. La Direction valide ou remet un rapport en brouillon. Les rapports et indicateurs validés sont verrouillés. La génération n'est permise qu'en brouillon et remplace les lignes précédemment générées.

Les indicateurs de stock et de solde utilisent l'état courant, non une photographie historique. Les montants utilisent la devise de la société Odoo. Voir [50_indicateurs.md](50_indicateurs.md) pour le détail des sources.

## Sécurité

Les groupes `group_saf_user`, `group_saf_site_manager` et `group_saf_director` s'héritent dans cet ordre. Les ACL donnent aux deux premiers la lecture/création/modification sans suppression; Direction peut aussi supprimer. La validation et la réouverture des rapports sont limitées à Direction.

Aucune règle d'enregistrement ne limite automatiquement les données au site d'un utilisateur. Cette politique doit être décidée et configurée avant une mise en production multi-sites.

## Interface et tests

- Vues et menus : `views/saf_views.xml`, `views/menu.xml`.
- Tableau de bord OWL : `static/src/js/dashboard.js`, `static/src/xml/dashboard.xml`.
- Styles : `static/src/scss/saf.scss`.
- Tests ORM : `tests/test_saf.py`, `tests/test_integrations.py`.
- Exécuter avec `scripts\\04_lancer_tests.bat` sur la base de test dédiée.

Le tableau de bord affiche des agrégats globaux issus des données accessibles à l'utilisateur; il n'applique pas de filtre de site ni de période. Cette version ne contient pas de contrôleur d'export PDF/Excel.
