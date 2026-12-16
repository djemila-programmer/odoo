# Tests fonctionnels

Exécuter les tests automatisés avec `scripts\04_lancer_tests.bat` sur la base dédiée `saf_management_test`.

Les tests couvrent :
- le contrôle des dates de voyage et de période du rapport ;
- la génération des 51 lignes du questionnaire, y compris le numéro 35 répété et le calcul du chiffre d'affaires/résultat ;
- les droits de validation par Direction et le verrouillage/réouverture des rapports validés ;
- les relations entre SAF, Ventes, Achats et Comptabilité.

Avant une mise en production, compléter ces tests automatisés par une recette métier : rapprocher chaque indicateur avec ses pièces justificatives, vérifier les droits réels et confirmer les règles comptables SAF.
