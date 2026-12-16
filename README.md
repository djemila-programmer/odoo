# Gestion SAF — Odoo 19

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
- Rapports : synthèse mensuelle des 50 numéros du questionnaire SAF (51 lignes, car le n° 35 apparaît deux fois dans le document d'origine).

## Applications Odoo utilisées
Le module SAF dépend des applications Odoo suivantes, qui doivent être disponibles dans l'instance :
- **Ventes** (`sale_management`) : associer une commande client à un ou plusieurs voyages SAF.
- **Achats** (`purchase`) : associer une commande fournisseur aux opérations SAF de carburant, de maintenance et de stock.
- **Inventaire** (`stock`) : référencer un mouvement de stock Odoo depuis un mouvement de stock SAF.
- **Facturation / Comptabilité** (`account`) : associer une facture Odoo à une facture SAF et relier une facture comptable à un voyage.
- **Contacts, messagerie et interface Web** (`base`, `mail`, `web`) : services Odoo utilisés par les fiches, le suivi des activités et l'interface.

## Relations entre SAF et les applications Odoo
| Application Odoo | Relation disponible | Où retrouver le lien |
|---|---|---|
| Ventes | Une commande de vente peut être reliée à un voyage SAF. | Champ **Commande de vente** du voyage; voyages liés dans l'onglet **Logistique SAF** de la commande. |
| Achats | Une commande d'achat peut être reliée à une opération de carburant, de maintenance ou à un mouvement de stock SAF. | Champ **Commande d'achat** de l'opération; opérations liées dans l'onglet **Opérations SAF** de la commande. |
| Inventaire | Un mouvement de stock SAF peut référencer un mouvement Odoo. | Champ **Mouvement Odoo** du mouvement SAF. |
| Facturation / Comptabilité | Une facture client ou fournisseur Odoo peut être associée à une facture SAF; une facture client Odoo peut aussi être reliée à un voyage. | Champ **Facture Odoo** de la facture SAF; champs de factures du voyage et onglet **Opérations SAF** de la pièce comptable. |

Ces champs créent des relations entre les enregistrements, pas une synchronisation complète : SAF ne crée pas automatiquement de commande, livraison, réception, mouvement de stock, facture ou paiement Odoo. Les documents Odoo conservent leur cycle de validation dans leur application respective. Les champs correspondants ne sont visibles que pour les utilisateurs ayant les droits Odoo requis.

## Installation
1. Utiliser une instance Odoo 19 (Community ou Enterprise) et PostgreSQL compatible.
2. Copier `addons/saf_management` dans un répertoire d'addons.
3. Ajouter ce répertoire à `addons_path` dans `odoo.conf`.
4. Redémarrer Odoo, mettre à jour la liste des applications puis installer **SAF Management**.
5. Pour une base existante : `odoo-bin -d NOM_BASE -u saf_management --stop-after-init`.

Le [guide d'installation](docs/GUIDE_INSTALLATION.md) décrit les scripts Windows et l'installation manuelle.

## Comptes et droits
Les groupes SAF sont déclarés dans `addons/saf_management/security/security.xml` :
- SAF / Utilisateur : consultation, création et modification des données SAF.
- SAF / Responsable de site : hérite des droits Utilisateur; aucune restriction automatique par site n'est configurée.
- SAF / Direction : hérite des rôles précédents et peut aussi supprimer les enregistrements.

Les rapports peuvent être validés par le groupe Direction. Les accès doivent être adaptés à l'organigramme réel et aux exigences de confidentialité de SAF avant mise en production.

## Données et indicateurs
Les trois sites (Ouagadougou, Bobo-Dioulasso et Abidjan) sont créés à l'installation. Aucune donnée financière ou opérationnelle n'est pré-remplie; les indicateurs du tableau de bord et des rapports proviennent des données saisies.
Le rapport mensuel génère 51 lignes pour les 50 numéros du questionnaire, car le numéro 35 est répété dans le document source. Les factures Odoo liées contribuent aux indicateurs financiers lorsqu'elles sont comptabilisées. Le détail des calculs figure dans [docs/50_indicateurs.md](docs/50_indicateurs.md).

## Limites et mise en production
Cette application doit être validée sur une base de test avant sa mise en production. Confirmer les règles comptables et fiscales, les devises, les workflows d'approbation, les profils utilisateurs et les modèles de documents. Les relations avec Ventes, Achats, Inventaire et Comptabilité ne remplacent pas leurs workflows et n'automatisent pas la création ou la validation des pièces. Les exports SAF PDF/Excel, les intégrations GPS, SMS, banques et SONABHY ne sont pas inclus.
