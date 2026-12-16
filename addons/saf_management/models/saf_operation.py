# -*- coding: utf-8 -*-
from odoo import api, fields, models
from .saf_common import SITES


class SafTrip(models.Model):
    _name = 'saf.trip'
    _description = 'Voyage / transport'
    _inherit = ['mail.thread']
    _order = 'load_date desc, id desc'

    name = fields.Char('Référence', readonly=True, copy=False, default='Nouveau')
    vehicle_id = fields.Many2one('saf.vehicle', string='Camion', required=True, tracking=True)
    driver_id = fields.Many2one('saf.driver', string='Chauffeur', tracking=True,
                                compute='_compute_driver', store=True, readonly=False)
    client = fields.Selection([
        ('saf', 'SAF'),
        ('socodifa', 'SOCODIFA'),
        ('sofao', 'SOFAO GROUPE'),
        ('other', 'Autre'),
    ], string='Chargé au compte de', default='saf', required=True)
    loading_site = fields.Selection(SITES, string='Site de chargement', required=True, default='abidjan')
    load_date = fields.Date('Date de chargement', required=True, default=fields.Date.context_today)
    destination = fields.Char('Destination')
    is_local = fields.Boolean('Voyage local', help="Voyage effectué localement (hors transit international).")
    to_socodifa_warehouse = fields.Boolean("Vers un entrepôt SOCODIFA")
    crossed_border = fields.Boolean('Frontière de Niangoloko franchie')
    border_date = fields.Date('Date de franchissement')
    unloaded = fields.Boolean('Dépoté')
    unload_date = fields.Date('Date de dépotage')
    revenue = fields.Float("Chiffre d'affaires du voyage (F CFA)")
    state = fields.Selection([
        ('loaded', 'Chargé'),
        ('crossed', 'Frontière franchie'),
        ('unloaded', 'Dépoté'),
    ], string='Étape', compute='_compute_state', store=True)
    note = fields.Text('Remarques')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('vehicle_id')
    def _compute_driver(self):
        for rec in self:
            if rec.vehicle_id and not rec.driver_id:
                rec.driver_id = rec.vehicle_id.driver_id

    @api.depends('crossed_border', 'unloaded')
    def _compute_state(self):
        for rec in self:
            rec.state = 'unloaded' if rec.unloaded else ('crossed' if rec.crossed_border else 'loaded')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nouveau') == 'Nouveau':
                vals['name'] = self.env['ir.sequence'].next_by_code('saf.trip') or 'Nouveau'
        return super().create(vals_list)


class SafVoucher(models.Model):
    _name = 'saf.voucher'
    _description = 'Bon de sortie'
    _order = 'date desc, id desc'

    name = fields.Char('N° du bon', readonly=True, copy=False, default='Nouveau')
    date = fields.Date('Date d\'émission', required=True, default=fields.Date.context_today)
    site = fields.Selection([('ouaga', 'Ouagadougou'), ('bobo', 'Bobo-Dioulasso')],
                            string="Site d'émission", required=True, default='ouaga')
    vehicle_id = fields.Many2one('saf.vehicle', string='Camion', required=True)
    value = fields.Float('Valeur du bon (F CFA)')
    loaded = fields.Boolean('A fait l\'objet de chargement', default=True)
    trip_id = fields.Many2one('saf.trip', string='Voyage lié')
    note = fields.Char('Remarques')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nouveau') == 'Nouveau':
                vals['name'] = self.env['ir.sequence'].next_by_code('saf.voucher') or 'Nouveau'
        return super().create(vals_list)


class SafFuel(models.Model):
    _name = 'saf.fuel'
    _description = 'Consommation de carburant'
    _order = 'date desc, id desc'

    name = fields.Char('Référence', compute='_compute_name', store=True)
    date = fields.Date('Date', required=True, default=fields.Date.context_today)
    vehicle_id = fields.Many2one('saf.vehicle', string='Camion', required=True)
    driver_id = fields.Many2one('saf.driver', string='Chauffeur')
    site = fields.Selection(SITES, string='Site', required=True, default='abidjan')
    source = fields.Selection([
        ('sonabhy', 'Bon SONABHY'),
        ('station', 'Station-service'),
        ('other', 'Autre'),
    ], string='Source', default='station', required=True)
    sonabhy_ref = fields.Char('N° du bon SONABHY')
    liters = fields.Float('Quantité (litres)')
    amount = fields.Float('Montant (F CFA)')
    note = fields.Char('Remarques')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('vehicle_id', 'date')
    def _compute_name(self):
        for rec in self:
            rec.name = '%s - %s' % (rec.vehicle_id.name or '', rec.date or '')


class SafMaintenance(models.Model):
    _name = 'saf.maintenance'
    _description = 'Entretien / réparation'
    _inherit = ['mail.thread']
    _order = 'date desc, id desc'

    name = fields.Char('Intitulé', required=True)
    date = fields.Date('Date', required=True, default=fields.Date.context_today)
    vehicle_id = fields.Many2one('saf.vehicle', string='Camion', required=True, tracking=True)
    brand = fields.Selection(related='vehicle_id.brand', store=True, string='Marque')
    site = fields.Selection(SITES, string='Site', required=True, default='abidjan')
    kind = fields.Selection([
        ('oil_change', 'Vidange'),
        ('repair', 'Réparation'),
        ('service', 'Entretien courant'),
        ('other', 'Autre'),
    ], string='Type', required=True, default='service')
    supplier_id = fields.Many2one('saf.supplier', string='Prestataire / fournisseur')
    cost = fields.Float('Coût décaissé (F CFA)')
    description = fields.Text('Description des travaux')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)


class SafTireUsage(models.Model):
    _name = 'saf.tire.usage'
    _description = 'Utilisation de pneus'
    _order = 'date desc, id desc'

    date = fields.Date('Date', required=True, default=fields.Date.context_today)
    vehicle_id = fields.Many2one('saf.vehicle', string='Camion', required=True)
    site = fields.Selection(SITES, string='Site', required=True, default='ouaga')
    quantity = fields.Integer('Nombre de pneus', required=True, default=1)
    reason = fields.Char('Motif (remplacement, crevaison...)')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)


class SafStockItem(models.Model):
    _name = 'saf.stock.item'
    _description = 'Stock d\'entrepôt (pneus, filtres, pièces)'
    _order = 'site, kind, name'

    name = fields.Char('Article', required=True)
    kind = fields.Selection([
        ('tire', 'Pneu'),
        ('filter', 'Filtre'),
        ('part', 'Pièce de rechange'),
    ], string='Catégorie', required=True, default='part')
    site = fields.Selection([('ouaga', 'Ouagadougou'), ('bobo', 'Bobo-Dioulasso')],
                            string='Entrepôt', required=True, default='ouaga')
    quantity = fields.Float('Quantité en stock', default=0.0)
    min_quantity = fields.Float('Seuil d\'alerte')
    below_min = fields.Boolean('Sous le seuil', compute='_compute_below_min', store=True)
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    _item_uniq = models.Constraint('UNIQUE(name, kind, site, company_id)',
                                   "Cet article existe déjà dans cet entrepôt.")

    @api.depends('quantity', 'min_quantity')
    def _compute_below_min(self):
        for rec in self:
            rec.below_min = rec.min_quantity > 0 and rec.quantity <= rec.min_quantity


class SafIncident(models.Model):
    _name = 'saf.incident'
    _description = 'Incident (accident, absence, lettre, manquant)'
    _inherit = ['mail.thread']
    _order = 'date desc, id desc'

    name = fields.Char('Objet', required=True)
    date = fields.Date('Date', required=True, default=fields.Date.context_today)
    kind = fields.Selection([
        ('accident', 'Accident de camion'),
        ('absence', 'Absence de chauffeur'),
        ('letter', "Lettre d'explication"),
        ('shortage', 'Manquant (carburant / marchandises)'),
    ], string='Type', required=True, default='accident', tracking=True)
    vehicle_id = fields.Many2one('saf.vehicle', string='Camion')
    driver_id = fields.Many2one('saf.driver', string='Chauffeur')
    amount = fields.Float('Montant (F CFA)', help="Utilisé pour les manquants.")
    description = fields.Text('Détails')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)
