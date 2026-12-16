# Rapport de tests — SAF MANAGEMENT (module `saf_management`)

**Date** : 13 décembre 2026 · **Environnement de test** : Odoo 19.0 (sources officielles, branche `19.0`),
Python 3.12, PostgreSQL 16, wkhtmltopdf 0.12.6, **Linux** (environnement distant de l'auteur).

## 1. Résultats
| Niveau | Résultat |
|---|---|
| Installation du module sur base neuve, sans et avec données de démonstration | ✅ aucune erreur ni avertissement du module |
| Chargement des fichiers XML (vues, sécurité, données, rapport, menus) | ✅ |
| Tests automatisés Odoo (`--test-tags /saf_management`) | ✅ **29 / 29** (0 échec, 0 erreur) |
| Test de bout en bout sur serveur Odoo lancé (`tools/test_live_server.py`) | ✅ **30 / 30** |
| Rendu dans un navigateur réel (Chromium headless, Linux) : tableau de bord, barre latérale, kanban, formulaire, 1920 / 1440 / 900 / 420 px | ✅ aucune erreur JavaScript ; captures dans `docs/exemples/` |

## 2. Couverture des tests automatisés (29)
- **Catalogue** : 51 lignes, numéros 1 à 50 tous présents, doublon n° 35 conservé, anomalies « 31 novembre » (n° 25 et 33) signalées, libellé d'origine non modifié.
- **Rapport** : génération des 51 lignes, bornes de période (mars, février bissextile), unicité mois/année, année invalide, création manuelle de ligne interdite.
- **Calculs** : agrégats automatiques (voyages, carburant, entretien, vidanges par marque, pneus, trésorerie, CA), n° 17 = 14+15+16, n° 50 = CA − charges, indicateur dérivé non modifiable.
- **Workflow** : brouillon → soumis → validé ; refus avec motif puis resoumission ; soumission bloquée si obligatoires manquants ; activité créée pour l'administrateur.
- **Protection** : rapport validé non modifiable (administrateur et responsable), suppression refusée, remise en brouillon explicite par un administrateur ; rapport soumis non modifiable par le responsable ; un responsable ne modifie pas le rapport d'un autre.
- **Droits** : consultation = lecture des rapports validés uniquement, écriture/création refusées ; catalogue réservé à l'administrateur ; responsable peut saisir les opérations.
- **Tableau de bord** : données avec filtre par site, site invalide ignoré, fil d'activités, indicateurs (pneus, dépenses), profil Consultation sans donnée de rapports non validés.
- **Relations** : compteurs camion (voyages, carburant, entretiens), séquence et étapes d'un voyage, états de paiement d'une facture, alertes de stock, tableau de bord.
- **Rapports** : rendu QWeb du PDF ; export Excel via HTTP (contenu, 2 feuilles, accès refusé sans connexion).

## 3. Test de bout en bout sur serveur réel (29 vérifications)
Connexion ; chargement des vues (liste/formulaire/recherche/graphique/pivot) de **18 actions** ; tableau de bord ;
création d'un rapport via l'assistant mois/année avec pré-remplissage depuis les données de démo ; saisie manuelle ;
soumission ; validation ; contrôle CA − charges = résultat ; refus d'écriture sur rapport validé ;
**génération d'un vrai PDF** par wkhtmltopdf (4 pages A4, contrôlé visuellement) ; **génération d'un vrai fichier Excel**
(2 feuilles, 51 lignes d'indicateurs) ; accès au client web.
Exemples produits : `docs/exemples/exemple_rapport_mensuel.pdf` et `.xlsx`.

## 3 bis. Contrôle visuel dans un navigateur (Chromium headless)
Connexion, ouverture du tableau de bord, changement de mois et de site, ouverture des sous-menus de la barre latérale,
navigation vers les camions (kanban) et le formulaire de rapport, en 1920, 1440, 900 et 420 px. Les captures sont dans `docs/exemples/`.
Un message « OwlError » observé une fois venait d'un identifiant de rapport supprimé par le test lui-même (pas du module).

## 4. Défauts trouvés et corrigés pendant les tests
1. Un responsable ne pouvait pas soumettre son propre rapport (la règle d'écriture revérifie l'état après modification) → transition écrite en `sudo()` après contrôle d'identité.
2. PDF : titres de catégories illisibles (texte foncé sur fond bleu) et valeurs mal alignées → gabarit QWeb corrigé.
3. Script de test serveur non rejouable → nettoyage préalable ajouté.
4. Tableau de bord : en-tête écrasé par le conteneur flex d'Odoo (boutons hors zone visible) ; période par défaut vide (« ▼ 100 % » partout) ; grille avec trous.
5. Alerte « rapports en retard » : champ `is_late` non recherchable (et Odoo 19 transforme `= True` en `in [True]`) → recherche implémentée et testée.
6. Année affichée « 2,026 » ; décimales inutiles sur les nombres entiers (« 2.00 ») ; accessibilité des icônes (avertissements Odoo).

## 5. NON testé / réserves (à lire avant la démonstration)
- **Scripts Windows (`.bat`/`.ps1`) : non exécutés sur Windows.** Ils ont été écrits avec soin mais jamais lancés sur une machine Windows ; les chemins de détection, l'analyse de `odoo.conf` et l'ouverture du navigateur sont à valider sur votre poste. En cas d'échec : `config\chemins_manuels.bat` ou la commande manuelle du guide.
- **Votre environnement réel n'a pas été inspecté** (version, port, PostgreSQL, chemins) : seule la version « 19 » que vous avez indiquée a servi de base. Le script `00_detecter_environnement.bat` fait cette vérification chez vous.
- **Navigateurs** : le rendu a été contrôlé avec Chromium (Linux) uniquement ; non testé sous Firefox, Safari ni Chrome/Edge Windows (aucun problème attendu, mais à vérifier). Les polices dépendent de celles installées sur le poste.
- **Logo** : reproduction typographique du logo de la maquette ; à remplacer par le fichier officiel de SAF.
- Fonctionnalités des prompts **non réalisées** (modules séparés, 9 profils, restrictions par site, lien comptabilité) : voir `docs/CONFORMITE_PROMPTS.md`.
- Pas testé : autres versions d'Odoo, forte volumétrie, accès concurrents, multi-sociétés, envoi réel d'e-mails de notification.
- Règles métier à faire valider par la direction SAF : interprétation du n° 7 (litres), du n° 46 (créance), du n° 47 (masse salariale du mois), et valeurs « à date » (état courant au moment du calcul).
