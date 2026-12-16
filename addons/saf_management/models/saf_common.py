# -*- coding: utf-8 -*-
"""Constantes partagées entre les modèles SAF."""

SITES = [
    ('abidjan', 'Abidjan'),
    ('bobo', 'Bobo-Dioulasso'),
    ('ouaga', 'Ouagadougou'),
]

MONTHS = [
    ('1', 'Janvier'), ('2', 'Février'), ('3', 'Mars'), ('4', 'Avril'),
    ('5', 'Mai'), ('6', 'Juin'), ('7', 'Juillet'), ('8', 'Août'),
    ('9', 'Septembre'), ('10', 'Octobre'), ('11', 'Novembre'), ('12', 'Décembre'),
]
MONTH_NAMES = {int(k): v for k, v in MONTHS}

CATEGORIES = [
    ('transport', 'Chargements et transport'),
    ('fuel', 'Carburant'),
    ('voucher', 'Bons de sortie'),
    ('maintenance', 'Entretien et maintenance'),
    ('tire', 'Pneus et pièces de rechange'),
    ('fleet', 'Parc de camions'),
    ('driver', 'Chauffeurs et personnel'),
    ('treasury', 'Trésorerie'),
    ('supplier', 'Factures et fournisseurs'),
    ('finance', 'Chiffre d\'affaires et résultat'),
]

# Abréviations lisibles pour les axes de graphiques
MONTH_SHORT = {1: 'Janv', 2: 'Févr', 3: 'Mars', 4: 'Avr', 5: 'Mai', 6: 'Juin',
               7: 'Juil', 8: 'Août', 9: 'Sept', 10: 'Oct', 11: 'Nov', 12: 'Déc'}
