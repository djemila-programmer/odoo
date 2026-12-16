# Vérification du module

Les tests automatisés sont définis dans `addons/saf_management/tests/` et s'exécutent avec :

```powershell
scripts\04_lancer_tests.bat
```

Le script utilise la base dédiée `saf_management_test`, met à jour le module et lance les tests Odoo du module. Il ne cible pas la base de production `saf_management`.

Les tests couvrent les dates de voyage et de rapport, la génération des 51 lignes du questionnaire (dont le doublon n° 35), les droits de validation et le verrouillage/réouverture, ainsi que les relations avec Ventes, Achats et Comptabilité.

Dernière vérification locale : **9 tests exécutés, 0 échec et 0 erreur** sur `saf_management_test`. Cette base préexistante contient des valeurs nulles pour `saf_report_indicator.report_id` et `label`, ce qui empêche Odoo d'appliquer les contraintes `NOT NULL`; vérifier également l'installation sur une base de test neuve avant la mise en production.

Les tests automatisés ne remplacent pas une recette métier ni le rapprochement des indicateurs avec les justificatifs SAF.
