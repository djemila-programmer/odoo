# Analyse du cahier des besoins — « FICHE DE QUESTIONNAIRE SAF D »

Source : questionnaire de fin de mois SAF (période 1er–30 novembre, à remettre le 1er décembre à 18h,
dossier physique ou e-mail à SOCODIFA). Les libellés d'origine sont conservés intégralement dans l'application
(Configuration → Catalogue des indicateurs, colonne « Libellé d'origine »).

## Incohérences relevées (aucune n'a été corrigée silencieusement)
1. **Numéro 35 en double** : « liste des restes des pièces de rechange… » et « nombre d'accidents ». Le document compte donc 51 lignes pour 50 numéros. L'application garde les deux lignes avec le numéro d'origine 35 et un rang technique distinct (35 et 36).
2. **Dates impossibles** : « 31 novembre » aux n° 25 et 33 (novembre a 30 jours). Interprété comme la fin de période, signalé sur la ligne et dans l'export.
3. **Période figée** : le document est écrit pour novembre ; l'application rend la période dynamique (mois/année).
4. **Doubles valeurs sur une ligne** : n° 18, 19, 20, 23, 26 (Ouaga/Bobo, Mercedes/Sinotruk, Caisse/Banque, Ouaga/Abidjan) — gérées par deux champs de réponse.
5. **Unité absente** : n° 7 « carburant total consommé » — litres supposés, à confirmer.
6. **Libellés ambigus** : n° 46 « créancier total des chauffeurs » (probablement « créance »), n° 47 « salaire total payé… au 30 novembre » (interprété comme masse salariale du mois).
7. **Fautes** : « entretient » (n° 4), « impayés » au lieu de « impayées », « emploie » (n° 43), « sinotroc » pour Sinotruk (n° 20), « 30novembre » (n° 19).
8. **Chevauchements logiques** : n° 17 doit égaler 14+15+16 (calculé) ; n° 7 devrait inclure le n° 3 ; n° 5 + n° 6 devraient couvrir les chargements du n° 1 — non imposé par l'application (à valider métier).

## Correspondance des 51 lignes
Mode : *Auto* = calculé depuis les opérations enregistrées ; *Dérivé* = calcul entre indicateurs ; *Manuelle* = saisie.

| Rang | N° orig. | Catégorie | Type | Mode | Anomalie |
|---|---|---|---|---|---|
| 1 | 1 | Chargements et transport | Nombre | Auto depuis les données |  |
| 2 | 2 | Chargements et transport | Nombre | Auto depuis les données |  |
| 3 | 3 | Carburant | F CFA | Auto depuis les données |  |
| 4 | 4 | Entretien et maintenance | F CFA | Auto depuis les données | ⚠ Faute d'orthographe dans l'original : « entretient ». |
| 5 | 5 | Chargements et transport | Nombre | Auto depuis les données |  |
| 6 | 6 | Chargements et transport | Nombre | Auto depuis les données |  |
| 7 | 7 | Carburant | Nombre | Auto depuis les données | ⚠ Unité non précisée dans l'original (litres supposés). À confirmer avec la direction. |
| 8 | 8 | Bons de sortie | Nombre | Auto depuis les données |  |
| 9 | 9 | Bons de sortie | Nombre | Auto depuis les données |  |
| 10 | 10 | Bons de sortie | F CFA | Auto depuis les données |  |
| 11 | 11 | Bons de sortie | F CFA | Auto depuis les données |  |
| 12 | 12 | Entretien et maintenance | F CFA | Auto depuis les données |  |
| 13 | 13 | Entretien et maintenance | F CFA | Auto depuis les données |  |
| 14 | 14 | Pneus et pièces | Nombre | Auto depuis les données |  |
| 15 | 15 | Pneus et pièces | Nombre | Auto depuis les données |  |
| 16 | 16 | Pneus et pièces | Nombre | Auto depuis les données |  |
| 17 | 17 | Pneus et pièces | Nombre | Calculé (dérivé) | ⚠ Calculé automatiquement : n° 14 + n° 15 + n° 16. |
| 18 | 18 | Pneus et pièces | Nombre ×2 | Auto depuis les données | ⚠ Deux valeurs attendues (Ouaga et Bobo) sur une seule ligne dans l'original. |
| 19 | 19 | Pneus et pièces | Nombre ×2 | Auto depuis les données | ⚠ Deux valeurs attendues (Bobo et Ouaga). Date « 30novembre » mal saisie (espace manquant). |
| 20 | 20 | Entretien et maintenance | Nombre ×2 | Auto depuis les données | ⚠ Deux valeurs attendues (Mercedes et Sinotruk). « sinotroc » écrit ainsi dans l'original. |
| 21 | 21 | Chargements et transport | Nombre | Auto depuis les données |  |
| 22 | 22 | Chargements et transport | Nombre | Auto depuis les données |  |
| 23 | 23 | Trésorerie | F CFA ×2 | Auto depuis les données | ⚠ Deux valeurs attendues (caisse et banque), à une heure précise (19h). |
| 24 | 24 | Factures et fournisseurs | F CFA | Auto depuis les données |  |
| 25 | 25 | Factures et fournisseurs | F CFA | Auto depuis les données | ⚠ DATE IMPOSSIBLE dans l'original : « 31 novembre » n'existe pas (novembre a 30 jours). Interprété comme la fin de la période. |
| 26 | 26 | Trésorerie | F CFA ×2 | Auto depuis les données | ⚠ Deux valeurs attendues (Ouaga et Abidjan). |
| 27 | 27 | Factures et fournisseurs | F CFA | Auto depuis les données |  |
| 28 | 28 | Factures et fournisseurs | F CFA | Auto depuis les données |  |
| 29 | 29 | Factures et fournisseurs | F CFA | Auto depuis les données |  |
| 30 | 30 | Factures et fournisseurs | F CFA | Auto depuis les données |  |
| 31 | 31 | Factures et fournisseurs | F CFA | Auto depuis les données |  |
| 32 | 32 | Carburant | Nombre | Auto depuis les données |  |
| 33 | 33 | Chargements et transport | Nombre | Auto depuis les données | ⚠ DATE IMPOSSIBLE dans l'original : « 31 novembre » n'existe pas. Interprété comme le 30 novembre. |
| 34 | 34 | Chargements et transport | Nombre | Auto depuis les données |  |
| 35 | 35 | Pneus et pièces | Texte | Auto depuis les données | ⚠ NUMÉRO EN DOUBLE : le n° 35 apparaît deux fois dans l'original (voir ligne suivante). Numéro conservé tel quel. |
| 36 | 35 | Parc de camions | Nombre | Auto depuis les données | ⚠ NUMÉRO EN DOUBLE : second « n° 35 » de l'original. Numéro d'origine conservé ; un rang technique distinct (36) est utilisé en interne. |
| 37 | 36 | Parc de camions | Nombre | Auto depuis les données |  |
| 38 | 37 | Chauffeurs et personnel | Nombre | Auto depuis les données |  |
| 39 | 38 | Chauffeurs et personnel | Nombre | Auto depuis les données |  |
| 40 | 39 | Chauffeurs et personnel | Nombre | Auto depuis les données |  |
| 41 | 40 | Chauffeurs et personnel | Nombre | Auto depuis les données |  |
| 42 | 41 | Chauffeurs et personnel | Nombre | Auto depuis les données |  |
| 43 | 42 | Chauffeurs et personnel | Nombre | Auto depuis les données |  |
| 44 | 43 | Chauffeurs et personnel | Nombre | Auto depuis les données | ⚠ Faute d'orthographe dans l'original : « emploie ». |
| 45 | 44 | Parc de camions | Nombre | Auto depuis les données |  |
| 46 | 45 | Chauffeurs et personnel | F CFA | Auto depuis les données |  |
| 47 | 46 | Chauffeurs et personnel | F CFA | Auto depuis les données | ⚠ « créancier » : probablement « créance » (somme due par les chauffeurs). À confirmer. |
| 48 | 47 | Chauffeurs et personnel | F CFA | Saisie manuelle | ⚠ Libellé « au 30 novembre » : interprété comme la masse salariale du mois. À confirmer. |
| 49 | 48 | CA et résultat | F CFA | Saisie manuelle |  |
| 50 | 49 | CA et résultat | F CFA | Auto depuis les données |  |
| 51 | 50 | CA et résultat | F CFA | Calculé (dérivé) | ⚠ Calculé automatiquement : n° 49 − n° 48. |
