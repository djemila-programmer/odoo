# Documentation utilisateur — SAF MANAGEMENT

## Profils
| Profil | Peut faire |
|---|---|
| **SAF / Utilisateur** | Consulter, créer et modifier les données SAF ; pas de suppression |
| **SAF / Responsable de site** | Inclut les droits Utilisateur ; aucune restriction automatique par site n'est configurée |
| **SAF / Direction** | Droits SAF complets, y compris suppression et accès à Configuration / Sites |

Attribution : Paramètres → Utilisateurs et sociétés → Utilisateurs → ouvrir le compte → onglet *Droits d'accès* → descendre jusqu'à *Gestion SAF* → choisir le rôle SAF.
Les rôles Odoo *User / Administrator* affichés en haut sont distincts des rôles SAF.

## Navigation (menu latéral)
Tableau de bord · Parc automobile (Camions, Chauffeurs, Incidents) · Transport (Voyages, Bons de sortie) ·
Carburant · Maintenance (Entretiens, Pneus utilisés, Stocks) · Fournisseurs (Fournisseurs, Factures) ·
Finances (Trésorerie, Évolution CA/charges/résultat) · Rapports mensuels · Configuration (Administrateur).

## Tableau de bord
Bandeau d'accueil avec **filtres Mois / Année / Site** (Ouagadougou, Bobo-Dioulasso, Abidjan ou « Tous les sites »)
et raccourcis (Nouveau rapport, Voyage, Carburant, Entretien, Facture).
- **6 cartes** : camions totaux, actifs, immobilisés, chargements, carburant (L), dépenses totales (carburant + entretien),
  avec l'évolution par rapport au mois précédent. Chaque carte ouvre la liste correspondante.
- **Graphiques** : activité mensuelle (6 mois), répartition par site, situation financière (recettes / dépenses), état du parc, impayés par fournisseur.
- **Alertes importantes** (cliquables) : camions immobilisés, stock faible, factures impayées, rapports en attente ou en retard, dépense de carburant inhabituelle.
- **Dernières activités**, **Indicateurs clés** (carburant, entretien, pneus, CA, résultat) et **Dernier rapport validé**.
Par défaut, le tableau de bord s'ouvre sur le dernier mois contenant de l'activité. Le filtre Site s'applique aux voyages, carburant,
entretiens, pneus, camions, chauffeurs et stocks ; la trésorerie et les rapports mensuels sont consolidés (tous sites).
La navigation se fait par la **barre latérale** bleu nuit (sur mobile : menu natif d'Odoo).

## Établir le rapport mensuel (les 50 indicateurs)
1. **Rapports mensuels → Nouveau rapport** : choisir **mois** et **année**, votre nom ; laisser coché
   « Pré-remplir depuis les données enregistrées ».
2. Le rapport s'ouvre avec les **51 lignes** du questionnaire (50 numéros + le n° 35 en double du document d'origine).
   Les indicateurs calculables sont déjà remplis (voyages, carburant, entretien, pneus, stocks, factures, effectifs…).
3. Complétez les autres : colonne **Valeur** (et **2e valeur** quand la ligne en demande deux : *Ouaga | Bobo*,
   *Mercedes | Sinotruk*, *Caisse | Banque*…). Le bouton *Saisie détaillée* (case « Renseignés ») ouvre la liste groupée par catégorie.
4. Les n° 17 (total pneus) et n° 50 (résultat = CA − charges) se calculent seuls.
5. **Confirmer les zéros** : si une valeur est réellement 0, ce bouton la marque comme renseignée.
6. **Brouillon** : enregistrez à tout moment, reprenez plus tard.
7. **Soumettre** : refusé tant qu'un indicateur obligatoire n'est pas renseigné (la liste manquante est affichée).
8. L'administrateur reçoit une activité « Valider le rapport ». Il **Valide** ou **Refuse** (avec motif).
   En cas de refus, le responsable est notifié, corrige et resoumet.
9. **Rapport validé = verrouillé** : plus aucune modification, ni suppression. Seul un administrateur peut
   le *Remettre en brouillon* (action tracée dans l'historique du rapport).
10. **Imprimer (PDF)** et **Exporter (Excel)** disponibles à tout moment (l'Excel contient aussi la feuille « Anomalies du document »).

## Anomalies du cahier des besoins
Le bouton « Anomalies du cahier » (dans le rapport) liste les points relevés dans le document d'origine
(n° 35 en double, « 31 novembre » inexistant, doubles valeurs, fautes…). Les libellés d'origine sont conservés
tels quels dans Configuration → Catalogue des indicateurs.

## Données « à date »
Stocks, effectifs, impayés et camions immobilisés reflètent l'état **au moment du calcul**. Pour un mois clos,
calculez le rapport le plus tôt possible après la fin du mois (ou corrigez les valeurs à la main avant soumission).

## Liaisons avec les applications Odoo
La logistique et l'exécution des opérations restent dans **Gestion SAF**. Les documents commerciaux et comptables restent dans leurs applications Odoo :
- **Ventes → Transport** : ouvrir une commande de vente et utiliser l'onglet *Logistique SAF* pour retrouver ses voyages. Depuis un voyage SAF, le champ *Commande de vente* permet aussi de sélectionner la commande associée.
- **Achats → Opérations** : relier une commande d'achat à une opération Carburant, Maintenance ou Mouvement de stock. L'onglet *Opérations SAF* de la commande d'achat affiche les opérations liées.
- **Inventaire → Magasin SAF** : un mouvement de stock SAF peut référencer un mouvement Odoo. Ce lien sert à retrouver le document correspondant ; il ne modifie pas les quantités de l'autre système.
- **Facturation → SAF** : associer une facture client ou fournisseur Odoo à une facture SAF. Les factures Odoo sont également associables aux voyages. Les indicateurs d'impayés et de factures fournisseurs utilisent le montant comptable et le solde de la facture Odoo liée lorsqu'elle est comptabilisée ; les factures SAF non liées gardent leurs montants saisis dans SAF.

Les liaisons ne créent, ne valident et ne paient aucun document Odoo automatiquement. Les réceptions, lignes de commande, mouvements de stock et paiements restent à traiter dans les applications Odoo correspondantes. Les utilisateurs doivent avoir les droits Odoo Ventes, Achats, Inventaire ou Comptabilité pour voir et sélectionner les documents de ces applications.

## Indicateurs non calculés automatiquement
n° 47 (salaires) et n° 48 (charges) : pas de source fiable dans l'application, donc saisie manuelle.
