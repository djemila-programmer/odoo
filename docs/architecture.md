# Architecture

- Backend : addon Python Odoo 19, ORM PostgreSQL.
- Interface : vues natives Odoo + action client OWL pour le tableau de bord.
- Style : SCSS backend, palette bleu nuit / orange SAF.
- Modèles : sites, véhicules, chauffeurs, voyages, chargements, carburant, maintenance, articles et mouvements de stock, accidents, événements RH, mouvements financiers, factures, rapports et lignes d'indicateurs.
- Sécurité : groupes SAF Utilisateur, Responsable de site, Direction et ACL par modèle.

## Évolutions prévues
- Règles record-rule strictes par site après validation de l'organigramme.
- Workflow d'approbation par type de dépense et seuil.
- Import Excel des historiques.
- Intégration comptable avec les journaux Odoo.
- Géolocalisation/GPS et alertes SMS après choix du fournisseur.
- Valorisation FIFO/AVCO des stocks et inventaires datés.
