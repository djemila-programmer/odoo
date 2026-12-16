# SAF Management — Odoo 19

Module métier de gestion du parc automobile et des opérations de transport SAF.

## Périmètre fonctionnel
- Sites : Ouagadougou, Bobo-Dioulasso, Abidjan.
- Parc : véhicules, chauffeurs, affectations et immobilisations.
- Transport : voyages, chargements, dépotage et passage à Niangoloko.
- Carburant : bons, achats/approvisionnements, consommation et écarts.
- Maintenance : interventions, vidanges, dépenses et immobilisations.
- Magasin : pneus, filtres et pièces de rechange par site.
- RH : personnel, absences, lettres d'explication, recrutements, démissions.
- Finances : caisse/banque, factures clients et fournisseurs, préfinancements, charges, créances chauffeurs.
- Rapports : génération d'une synthèse mensuelle contenant les 50 indicateurs du questionnaire SAF.

## Installation
1. Utiliser une instance Odoo 19 (Community ou Enterprise) et PostgreSQL compatible.
2. Copier `addons/saf_management` dans un répertoire d'addons.
3. Ajouter ce répertoire à `addons_path` dans `odoo.conf`.
4. Redémarrer Odoo, mettre à jour la liste des applications puis installer **SAF Management**.
5. Pour une base existante : `odoo-bin -d NOM_BASE -u saf_management --stop-after-init`.

## Démonstration locale (Docker)
Le fichier `docker-compose.yml` à la racine démarre PostgreSQL et Odoo 19.
Exécuter `docker compose up -d`, puis ouvrir http://localhost:8069.
Créer une base de données et installer le module.

## Comptes et droits
Les groupes SAF sont déclarés dans `security/security.xml` :
- SAF / Utilisateur : saisie opérationnelle.
- SAF / Responsable de site : gestion du site et validation opérationnelle.
- SAF / Direction : accès complet et rapports.

Les règles d'accès de base sont fournies. Elles doivent être adaptées à l'organigramme réel et aux exigences de confidentialité de SAF avant mise en production.

## Données et indicateurs
Le module ne pré-remplit pas de données financières ou opérationnelles réelles. Les chiffres du tableau de bord proviennent des enregistrements saisis.
Les 50 indicateurs du questionnaire sont définis dans `docs/50_indicateurs.md`. Certains indicateurs sont calculés directement à partir des opérations; ceux qui nécessitent une pièce justificative ou une valeur de clôture disposent d'un champ de saisie dédié et sont signalés comme tels dans le rapport.

## Limites et mise en production
Ce ZIP est un livrable logiciel complet de première version, mais il ne constitue pas une certification Odoo. Il faut le tester sur une copie de la base SAF, confirmer les règles comptables/fiscales, les devises, les workflows d'approbation, les profils utilisateurs et les modèles de documents. Les intégrations GPS, SMS, banques, SONABHY et comptabilité légale ne sont pas activées automatiquement.
