# Conformité aux prompts « SAF Management » (Odoo 19)

Tableau honnête de ce qui est réalisé, partiellement réalisé ou **non réalisé** par rapport aux deux prompts fournis.

| Exigence | Statut | Détail |
|---|---|---|
| Les 50 indicateurs du questionnaire | ✅ | 51 lignes (n° 35 en double conservé), libellés d'origine intacts, anomalies signalées, calcul auto quand la donnée source existe |
| Design « Dark Premium Corporate », palette officielle | ✅ | Barre latérale bleu nuit, barre supérieure bleu nuit, accent orange #D97706, fond gris clair #F1F3F7, vert/rouge pour indicateurs/alertes. Tableaux et formulaires restent clairs (comme demandé : « interface claire pour les tableaux et formulaires ») |
| Logo SAF dans la navigation | ✅ | `static/description/logo.svg` (reproduction typographique du logo de la maquette ; remplacez-le par votre fichier officiel) |
| Tableau de bord (cartes, graphiques, alertes, filtres période et site) | ✅ | Voir documentation utilisateur. Les indicateurs « camions ayant franchi la frontière » et « nombre de pneus » : pneus affiché ; frontière calculée dans les données et dans le rapport, **pas de carte dédiée** |
| Filtre par société | ❌ | Application mono-société |
| Gestion du parc, transport, carburant, maintenance, RH, finances, rapports | ✅ | Voir documentation technique |
| Alertes : immobilisés, stocks, impayés, rapports non soumis | ✅ | |
| Alertes : anomalies de consommation, dépenses inhabituelles | 🟡 | Une seule règle : dépense de carburant > 1,5 × la moyenne des mois précédents (≥ 3 mois d'historique). Aucun seuil inventé pour les autres dépenses |
| Rapport mensuel : sélection mois/année, calculs, validation, PDF, Excel, historique | ✅ | |
| Rapport : synthèse par site, comparaison entre périodes | 🟡 | Le rapport est consolidé ; la répartition par site et la comparaison au mois précédent sont au tableau de bord, pas dans le PDF |
| Multi-sites (Ouagadougou, Bobo, Abidjan), vue consolidée | 🟡 | Trois sites fixes (liste de choix). **Pas de modèle « Site » extensible** : ajouter un site demande une modification du code |
| Restrictions d'accès par site | ❌ | Les droits dépendent du profil, pas du site |
| 9 profils d'utilisateurs (direction, responsable de site, transport, maintenance, carburant, RH, finance, saisie, admin) | ❌ | **3 profils** : Consultation, Responsable, Administrateur (ce que demandait le premier cahier des besoins) |
| 9 modules séparés (`saf_core`, `saf_fleet`, … `saf_theme`) | ❌ | **Un seul module** `saf_management`, organisé par fichiers. Le découpage est possible mais n'a pas été fait : il aurait multiplié les risques sans améliorer le fonctionnement |
| Lien avec la comptabilité native d'Odoo | ❌ | Les factures/trésorerie sont des modèles internes ; aucune dépendance à `account` |
| Carte de suivi des camions (géolocalisation) | ❌ | Non demandée dans les 50 indicateurs, non développée |
| Icônes Lucide | 🟡 | Icônes FontAwesome (fournies nativement par Odoo 19), cohérentes transport/logistique |
| Traçabilité, protection contre les modifications | ✅ | Suivi des champs (chatter), rapport validé verrouillé |
| Tests | ✅ | 29 tests automatisés + 30 vérifications sur serveur réel + contrôle visuel navigateur (voir RAPPORT_TESTS.md) |
| Docker / déploiement | 🟡 | `deployment/` fourni à titre d'exemple, **non testé** |
| Scripts Windows | 🟡 | Écrits, **non exécutés sur Windows** |
