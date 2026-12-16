# Guide utilisateur — Gestion SAF

## Profils et accès

Les groupes sont attribués dans **Paramètres → Utilisateurs et sociétés → Utilisateurs**, section **Gestion SAF**.

| Groupe | Droits SAF |
|---|---|
| SAF / Utilisateur | Lire, créer et modifier les données SAF; pas de suppression |
| SAF / Responsable de site | Hérite des droits Utilisateur. Aucun filtrage automatique par site n'est configuré |
| SAF / Direction | Hérite des rôles précédents; peut supprimer et valider les rapports |

Les droits Odoo Ventes, Achats, Inventaire et Comptabilité restent nécessaires pour accéder aux documents liés de ces applications.

## Pages

Le menu **Gestion SAF** contient :

- **Tableau de bord** : nombre total de camions, camions actifs et immobilisés, chargements, litres de carburant, dépenses de maintenance, voyages terminés et sites configurés. Les chiffres sont des totaux issus des enregistrements accessibles à l'utilisateur; il n'y a pas de filtre de période ou de site.
- **Parc automobile → Camions / Chauffeurs** : véhicules et chauffeurs, associés à un site.
- **Transport → Voyages / Chargements et bons de sortie** : opérations de transport, chargements, bons, passage à Niangoloko et dépotage.
- **Carburant / Maintenance** : ravitaillements, commandes d'achat associées, interventions et immobilisations.
- **Magasin et pièces → Articles et stocks / Mouvements** : quantités par site et mouvements. Une sortie supérieure au stock disponible est refusée.
- **Accidents et incidents / Ressources humaines** : événements et leur statut.
- **Finances → Trésorerie et charges / Factures et créances** : recettes, dépenses, factures et soldes.
- **Rapports mensuels** : génération et validation des indicateurs de période.
- **Configuration / Sites** : accessible au groupe Direction. Les sites Ouagadougou, Bobo-Dioulasso et Abidjan sont créés à l'installation.

## Créer un rapport mensuel

1. Ouvrir **Rapports mensuels → Nouveau**.
2. Saisir le nom, les dates de début et de fin. Sélectionner un ou plusieurs sites; laisser le champ vide pour inclure tous les sites.
3. Enregistrer, puis cliquer **Générer les indicateurs**. Le rapport contient 51 lignes pour les 50 numéros du questionnaire, le n° 35 étant répété dans le document source.
4. Vérifier les valeurs et ajouter les corrections ou précisions nécessaires. Les lignes sont modifiables tant que le rapport est en brouillon. Une nouvelle génération remplace toutes les lignes et leurs corrections.
5. Un membre de la **Direction** clique **Valider**. Le rapport et ses indicateurs sont alors verrouillés.
6. Pour corriger un rapport validé, la Direction clique **Remettre en brouillon**. Après correction, le rapport peut être généré à nouveau et validé.

Le rapport utilise les données saisies dans SAF et, lorsqu'elles sont liées et comptabilisées, les montants des factures Odoo. Les stocks, soldes et effectifs reflètent l'état au moment de la génération; les valeurs historiques ne sont pas reconstituées automatiquement.

## Limites fonctionnelles

- Cette version ne fournit pas d'export SAF PDF ou Excel.
- Le groupe Responsable de site n'impose pas de restriction de visibilité par site.
- Les liens vers Ventes, Achats, Inventaire et Comptabilité sont des associations de documents; ils ne créent, ne valident ni ne paient automatiquement les pièces Odoo.
- Les rapports ne remplacent pas le rapprochement avec les pièces comptables ni la validation des règles métier par SAF.
