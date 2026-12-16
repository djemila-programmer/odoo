# -*- coding: utf-8 -*-
from odoo import api, fields, models
from .saf_common import CATEGORIES


class SafIndicator(models.Model):
    _name = 'saf.indicator'
    _description = 'Indicateur du questionnaire mensuel SAF'
    _order = 'sequence'

    sequence = fields.Integer('Rang', required=True, help="Rang technique unique (1 à 51).")
    number = fields.Integer('N° (document d\'origine)', required=True,
                            help="Numéro tel qu'il figure dans le cahier des besoins. "
                                 "Le n° 35 apparaît deux fois dans l'original.")
    key = fields.Char('Clé technique', required=True)
    category = fields.Selection(CATEGORIES, string='Catégorie', required=True)
    unit = fields.Selection([
        ('count', 'Nombre'),
        ('amount', 'Montant (F CFA)'),
        ('text', 'Texte'),
    ], string='Type de réponse', required=True)
    label_original = fields.Text("Libellé d'origine (non modifié)", required=True)
    label = fields.Char('Libellé de travail', required=True,
                        help="Libellé dynamique : {period}, {end} et {month_label} sont remplacés par la période du rapport.")
    part1_label = fields.Char('Intitulé de la 1re valeur')
    part2_label = fields.Char('Intitulé de la 2e valeur')
    is_dual = fields.Boolean(compute='_compute_is_dual')
    can_auto = fields.Boolean('Calculable depuis les données', default=False,
                              help="La valeur peut être calculée à partir des opérations enregistrées.")
    is_derived = fields.Boolean('Calcul dérivé', default=False,
                                help="Calculé à partir d'autres indicateurs (non modifiable).")
    required = fields.Boolean('Obligatoire', default=True)
    anomaly_note = fields.Text("Anomalie / remarque sur le document d'origine")
    has_anomaly = fields.Boolean(compute='_compute_has_anomaly', store=True)
    active = fields.Boolean(default=True)

    _sequence_uniq = models.Constraint('UNIQUE(sequence)', "Le rang d'un indicateur doit être unique.")

    def _compute_is_dual(self):
        for rec in self:
            rec.is_dual = bool(rec.part1_label and rec.part2_label)

    @api.depends('anomaly_note')
    def _compute_has_anomaly(self):
        for rec in self:
            rec.has_anomaly = bool(rec.anomaly_note)
