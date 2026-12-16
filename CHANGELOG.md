# Changelog

## 1.0.0 — 13/12/2026
- Module `saf_management` pour Odoo 19.0 : camions, chauffeurs, voyages, bons de sortie, carburant,
  maintenance, pneus et stocks, fournisseurs, factures, trésorerie, incidents.
- Rapport mensuel (questionnaire de fin de mois) : 51 lignes (50 numéros + doublon n° 35), anomalies du cahier signalées,
  calculs automatiques, workflow brouillon → soumis → validé/refusé, verrouillage, PDF, Excel.
- Trois profils : Consultation, Responsable, Administrateur ; règles d'enregistrement sur les rapports.
- Thème « Dark Premium Corporate » : barre latérale bleu nuit, accents orange ambré, tableau de bord OWL
  (cartes, graphiques Chart.js, alertes, fil d'activités, filtres mois/année/site), vues kanban, responsive.
- 29 tests automatisés + test de bout en bout sur serveur réel (30 vérifications).
