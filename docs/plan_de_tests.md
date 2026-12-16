# Plan de tests fonctionnels

1. Installer le module sur une base Odoo 19 vierge.
2. Vérifier la création des trois sites.
3. Créer un camion et un chauffeur sur chaque site.
4. Créer un voyage local et un voyage international; vérifier les champs Niangoloko et dépotage.
5. Créer un bon de sortie chargé puis un bon non chargé; vérifier les indicateurs 8 à 11.
6. Saisir un achat carburant de 100 L à un prix unitaire connu; vérifier le calcul du montant.
7. Saisir une vidange et une réparation; vérifier les indicateurs 12, 13 et 20.
8. Créer un article pneu avec stock initial, faire une entrée puis une sortie; vérifier le stock et les indicateurs 14 à 19.
9. Créer une absence validée, une lettre d'explication, un recrutement et une démission; vérifier les indicateurs RH.
10. Saisir recettes, dépenses, salaires, préfinancements et manquants; vérifier les agrégats financiers.
11. Créer les factures SOFAO GROUPE, SOCODIFA, SITARAIL, SONABHY et Auto Master; vérifier les soldes.
12. Générer le rapport mensuel; vérifier que 50 lignes d'indicateurs sont produites.
13. Tester les accès avec chaque groupe.
14. Tester les filtres par site et rapprocher les résultats avec les pièces justificatives.
