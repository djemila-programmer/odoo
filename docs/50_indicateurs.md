# Les 50 indicateurs du questionnaire SAF

Les intitulés ci-dessous suivent le questionnaire SAF retrouvé dans le dossier. Il contient 50 numéros et 51 lignes, car le numéro 35 est répété. Les calculs s'appuient sur les données saisies dans les modules. Les méthodes sont explicitées pour ne pas présenter une estimation comme une donnée comptable certifiée.

| N° | Indicateur | Source / méthode |
|---:|---|---|
| 1 | Camions SAF chargés à Abidjan | Chargements site ABJ, compte SAF, chargement confirmé |
| 2 | Camions chargés au compte SOCODIFA | Chargements SOCODIFA confirmés |
| 3 | Frais carburant SAF à Abidjan | Montants des carburants ABJ / SAF |
| 4 | Décaissements entretien à Abidjan | Montants des interventions ABJ |
| 5 | Camions SAF ayant franchi Niangoloko | Voyages avec frontière cochée |
| 6 | Camions chargés n'ayant pas franchi Niangoloko | Chargements SAF associés à un voyage sans franchissement |
| 7 | Carburant total consommé par SAF | Litres des enregistrements SAF |
| 8 | Bons de sortie émis à Ouaga et Bobo | Bons de sortie sur sites OUA et BOB |
| 9 | Bons émis sans chargement | Bons dont le chargement n'est pas confirmé |
| 10 | Valeur totale des bons de sortie | Somme des valeurs des bons |
| 11 | Valeur des bons sans chargement | Somme des bons non chargés |
| 12 | Entretien à Bobo | Montants maintenance BOB |
| 13 | Entretien à Ouaga | Montants maintenance OUA |
| 14 | Pneus utilisés à Ouaga | Sorties de stock catégorie pneu OUA |
| 15 | Pneus utilisés à Bobo | Sorties de stock catégorie pneu BOB |
| 16 | Pneus utilisés à Abidjan | Sorties de stock catégorie pneu ABJ |
| 17 | Total pneus utilisés | Total des sorties pneu |
| 18 | Stock de pneus à Ouaga et Bobo | Quantité actuelle en stock; inventaire de clôture à réaliser |
| 19 | Filtres à l'entrepôt Bobo et Ouaga | Quantité actuelle en stock |
| 20 | Vidanges Mercedes et Sinotruk | Interventions de type vidange |
| 21 | Voyages locaux des camions SAF | Voyages de type local |
| 22 | Voyages locaux dans les entrepôts SOCODIFA | Voyages locaux avec case SOCODIFA cochée |
| 23 | Soldes caisse et banque SAF | Recettes moins dépenses saisies en caisse/banque; rapprochement requis |
| 24 | Factures impayées SOFAO GROUPE | Solde dû des factures ouvertes du tiers |
| 25 | Factures impayées SOCODIFA | Solde dû des factures ouvertes du tiers |
| 26 | Préfinancement SOCODIFA à Ouaga et Abidjan | Mouvements de type préfinancement |
| 27 | Facture transport local SOCODIFA | Factures du tiers SOCODIFA; classer les références pour isoler le local |
| 28 | Factures impayées SITARAIL | Solde dû du tiers |
| 29 | Factures impayées SONABHY | Solde dû du tiers |
| 30 | Facture Auto Master du mois | Factures fournisseur Auto Master sur la période |
| 31 | Factures cumulées autres fournisseurs | Factures fournisseurs sur la période |
| 32 | Bons pris à la SONABHY | Somme du nombre de bons dans les lignes carburant SONABHY |
| 33 | Camions dépotés | Voyages marqués dépotés |
| 34 | Camions non dépotés | Voyages terminés non marqués dépotés |
| 35 | Restes des pièces de rechange | Quantités stockées en catégorie pièces; détail disponible dans le magasin |
| 35 | Accidents des camions SAF | Enregistrements accidents sur la période |
| 36 | Camions immobilisés | Véhicules au statut immobilisé ou maintenance |
| 37 | Nombre de chauffeurs SAF | Chauffeurs actifs et secours |
| 38 | Absences des chauffeurs | Événements absence validés |
| 39 | Lettres d'explication émises | Événements lettre d'explication |
| 40 | Chauffeurs démissionnés | Événements démission |
| 41 | Chauffeurs sur banc de touche | Chauffeurs statut secours |
| 42 | Chauffeurs recrutés | Événements recrutement validés |
| 43 | Demandes d'emploi en attente | Événements demande de recrutement en brouillon |
| 44 | Effectif des camions SAF actifs | Véhicules actifs non immobilisés |
| 45 | Manquants carburant ou marchandises | Mouvements financiers de type manquant |
| 46 | Créancier total des chauffeurs | Somme des soldes chauffeur |
| 47 | Salaires payés au personnel | Mouvements financiers de type salaire |
| 48 | Charges totales SAF | Mouvements financiers de type dépense |
| 49 | Chiffre d'affaires SAF | Recettes des voyages et mouvements de recette |
| 50 | Résultat (CA - charges) | Chiffre d'affaires moins charges |

## Points à confirmer avec SAF avant exploitation officielle
- Le numéro 35 apparaît deux fois dans le questionnaire; les deux lignes gardent le code 35 dans le rapport (51 lignes au total).
- Les indicateurs 18, 19 et 35 sont des stocks à date de clôture. Pour une vraie reconstitution historique, il faut faire un inventaire daté ou activer une valorisation des mouvements.
- Les indicateurs 23 à 31 dépendent des règles de trésorerie, de facturation et du rapprochement comptable SAF.
- L'indicateur 49 est le chiffre d'affaires; l'indicateur 50 affiche le résultat calculé (CA moins charges).
- Les montants sont exprimés dans la devise de la société Odoo. Configurer la devise de la société selon la comptabilité SAF.
