# Architecture de Gestion SAF

- **Socle** : module Python pour Odoo 19, ORM PostgreSQL; dépend de `base`, `web`, `mail`, Ventes, Achats, Inventaire et Comptabilité.
- **Interface** : vues natives Odoo, tableau de bord OWL et thème SCSS bleu nuit/orange.
- **Domaine** : sites, véhicules, chauffeurs, transport, chargements, carburant, maintenance, magasin, incidents, RH, finances, factures et rapports mensuels.
- **Sécurité** : groupes SAF Utilisateur, Responsable de site et Direction; ACL par modèle, sans règle automatique d'isolation par site.
- **Rapports** : génération des 51 lignes correspondant aux 50 numéros du questionnaire; n° 35 répété, n° 49 chiffre d'affaires, n° 50 résultat. Validation et verrouillage par Direction.

## Relations avec Odoo

- Ventes : commandes reliées aux voyages SAF.
- Achats : commandes reliées aux opérations carburant, maintenance et mouvements de stock SAF.
- Inventaire : un mouvement SAF peut référencer un mouvement Odoo.
- Comptabilité : factures Odoo reliées aux factures SAF et aux voyages. Le type de facture est vérifié lors de l'association.

Les relations n'automatisent pas la création, la validation ou le paiement de documents Odoo.

## Limites à prendre en compte

- Les soldes de stock et plusieurs indicateurs sont calculés à partir de l'état courant, sans historique de clôture.
- Le tableau de bord présente des agrégats globaux, sans filtre de période/site.
- Les exports SAF PDF/Excel et les intégrations GPS, SMS et bancaires ne sont pas inclus.
- Les règles métier, les devises et la confidentialité par site doivent être validées avant la mise en production.
