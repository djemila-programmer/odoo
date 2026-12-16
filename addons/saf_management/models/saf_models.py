from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from dateutil.relativedelta import relativedelta
from datetime import date


class SafSite(models.Model):
    _name = "saf.site"
    _inherit = ["mail.thread"]
    _description = "Site SAF"
    _order = "name"

    name = fields.Char(string="Nom du site", required=True)
    code = fields.Char(string="Code du site", required=True, copy=False)
    active = fields.Boolean(string="Actif", default=True)
    city = fields.Char(string="Ville")
    country = fields.Char(string="Pays", default="Burkina Faso")
    manager_id = fields.Many2one("res.users", string="Responsable")
    _unique_code = models.Constraint("unique (code)", "Le code du site doit être unique.")


class SafVehicle(models.Model):
    _name = "saf.vehicle"
    _description = "Camion SAF"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(string="Immatriculation / Code", required=True, tracking=True)
    brand = fields.Selection([("mercedes", "Mercedes"), ("sinotruk", "Sinotruk"), ("other", "Autre")], string="Marque", default="other")
    model_name = fields.Char(string="Modèle")
    site_id = fields.Many2one("saf.site", string="Site", required=True, tracking=True)
    active = fields.Boolean(string="Actif", default=True)
    state = fields.Selection([("available", "Disponible"), ("assigned", "En mission"), ("maintenance", "En maintenance"), ("stopped", "Immobilisé")], string="État", default="available", tracking=True)
    acquisition_date = fields.Date(string="Date d'acquisition")
    registration_date = fields.Date(string="Date d'immatriculation")
    insurance_expiry = fields.Date(string="Fin de validité de l'assurance")
    technical_visit_expiry = fields.Date(string="Date limite de visite technique")
    mileage = fields.Float(string="Kilométrage")
    fuel_capacity = fields.Float(string="Capacité réservoir (L)")
    driver_id = fields.Many2one("saf.driver", string="Chauffeur habituel")
    trip_ids = fields.One2many("saf.trip", "vehicle_id", string="Voyages")
    maintenance_ids = fields.One2many("saf.maintenance", "vehicle_id", string="Entretiens et réparations")
    accident_ids = fields.One2many("saf.accident", "vehicle_id", string="Accidents et incidents")
    note = fields.Text(string="Observations")


class SafDriver(models.Model):
    _name = "saf.driver"
    _description = "Chauffeur SAF"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(string="Nom complet", required=True, tracking=True)
    phone = fields.Char(string="Téléphone")
    employee_code = fields.Char(string="Matricule")
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    state = fields.Selection([("active", "Actif"), ("backup", "Banc de touche / secours"), ("suspended", "Suspendu"), ("resigned", "Démissionné")], string="Statut", default="active", tracking=True)
    hire_date = fields.Date(string="Date d'embauche")
    resignation_date = fields.Date(string="Date de démission")
    license_number = fields.Char(string="Numéro de permis de conduire")
    license_expiry = fields.Date(string="Date d'expiration du permis")
    trip_ids = fields.One2many("saf.trip", "driver_id", string="Voyages")
    absence_ids = fields.One2many("saf.hr.event", "driver_id", string="Événements RH")
    advance_balance = fields.Monetary(currency_field="currency_id", string="Créancier chauffeur")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)


class SafTrip(models.Model):
    _name = "saf.trip"
    _description = "Voyage SAF"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "departure_date desc"

    name = fields.Char(string="Nom du voyage", default=lambda self: _("Nouveau voyage"), required=True, copy=False)
    sale_order_id = fields.Many2one("sale.order", string="Commande de vente", index=True, groups="sales_team.group_sale_salesman,base.group_system")
    invoice_ids = fields.Many2many(
        "account.move", "saf_trip_account_move_rel", "trip_id", "move_id",
        string="Factures Odoo", domain=[("move_type", "in", ("out_invoice", "out_refund"))],
        groups="account.group_account_invoice,base.group_system",
    )
    vehicle_id = fields.Many2one("saf.vehicle", string="Camion", required=True, tracking=True)
    driver_id = fields.Many2one("saf.driver", string="Chauffeur", required=True)
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    customer = fields.Char(string="Client / donneur d'ordre")
    reference = fields.Char(string="Référence dossier")
    trip_type = fields.Selection([("local", "Local"), ("intercity", "Interurbain"), ("international", "International")], string="Type de trajet", default="local", required=True)
    destination = fields.Char(string="Destination")
    departure_date = fields.Datetime(string="Date et heure de départ", default=fields.Datetime.now, required=True)
    arrival_date = fields.Datetime(string="Date et heure d'arrivée")
    state = fields.Selection([("draft", "Brouillon"), ("planned", "Planifié"), ("ongoing", "En cours"), ("done", "Terminé"), ("cancel", "Annulé")], string="État du voyage", default="draft", tracking=True)
    crossed_niangoloko = fields.Boolean(string="Frontière de Niangoloko franchie")
    crossing_date = fields.Datetime(string="Date et heure de franchissement")
    local_socodifa_warehouse = fields.Boolean(string="Voyage local dans un entrepôt SOCODIFA")
    unloaded = fields.Boolean(string="Camion dépoté")
    loading_ids = fields.One2many("saf.loading", "trip_id", string="Chargements")
    fuel_ids = fields.One2many("saf.fuel", "trip_id", string="Ravitaillements en carburant")
    revenue = fields.Monetary(currency_field="currency_id", string="Recette / CA")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    notes = fields.Text(string="Observations")

    @api.constrains("arrival_date", "departure_date")
    def _check_dates(self):
        for rec in self:
            if rec.arrival_date and rec.departure_date and rec.arrival_date < rec.departure_date:
                raise ValidationError(_("La date d'arrivée ne peut pas précéder le départ."))


class SafLoading(models.Model):
    _name = "saf.loading"
    _description = "Chargement et bon de sortie"
    _inherit = ["mail.thread"]
    _order = "loading_date desc"

    name = fields.Char(string="Référence du chargement", required=True, default=lambda self: _("Nouveau chargement"))
    loading_date = fields.Date(string="Date du chargement", default=fields.Date.context_today, required=True)
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    vehicle_id = fields.Many2one("saf.vehicle", string="Camion", required=True)
    trip_id = fields.Many2one("saf.trip", string="Voyage")
    account = fields.Selection([("saf", "SAF"), ("socodifa", "SOCODIFA")], string="Entité facturée", default="saf", required=True)
    customer = fields.Char(string="Client")
    is_exit_voucher = fields.Boolean(string="Bon de sortie")
    voucher_value = fields.Monetary(string="Valeur du bon", currency_field="currency_id")
    is_loaded = fields.Boolean(string="Chargement effectué", default=True)
    quantity = fields.Float(string="Quantité / tonnage")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    notes = fields.Text(string="Observations")


class SafFuel(models.Model):
    _name = "saf.fuel"
    _description = "Carburant et bons SONABHY"
    _inherit = ["mail.thread"]
    _order = "date desc"

    name = fields.Char(string="Référence de l'opération", required=True)
    date = fields.Date(string="Date", default=fields.Date.context_today, required=True)
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    vehicle_id = fields.Many2one("saf.vehicle", string="Camion")
    trip_id = fields.Many2one("saf.trip", string="Voyage")
    supplier = fields.Selection([("sonabhy", "SONABHY"), ("other", "Autre")], string="Fournisseur", default="sonabhy")
    purchase_order_id = fields.Many2one("purchase.order", string="Commande d'achat", index=True, groups="purchase.group_purchase_user,base.group_system")
    fuel_type = fields.Selection([("diesel", "Gasoil"), ("other", "Autre")], string="Type de carburant", default="diesel")
    liters = fields.Float(string="Litres")
    unit_price = fields.Monetary(string="Prix unitaire", currency_field="currency_id")
    amount = fields.Monetary(string="Montant total", compute="_compute_amount", store=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    voucher_count = fields.Integer(string="Nombre de bons", default=1)
    account = fields.Selection([("saf", "SAF"), ("socodifa", "SOCODIFA")], string="Entité", default="saf")
    shortage_liters = fields.Float(string="Manquant constaté (L)")
    notes = fields.Text(string="Observations")

    @api.depends("liters", "unit_price")
    def _compute_amount(self):
        for rec in self:
            rec.amount = rec.liters * rec.unit_price


class SafMaintenance(models.Model):
    _name = "saf.maintenance"
    _description = "Entretien et réparation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc"

    name = fields.Char(string="Objet de l'intervention", required=True)
    date = fields.Date(string="Date", default=fields.Date.context_today, required=True)
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    vehicle_id = fields.Many2one("saf.vehicle", string="Camion", required=True)
    maintenance_type = fields.Selection([("service", "Entretien"), ("oil", "Vidange"), ("repair", "Réparation"), ("tires", "Pneus"), ("other", "Autre")], string="Type d'intervention", required=True)
    provider = fields.Char(string="Prestataire")
    purchase_order_id = fields.Many2one("purchase.order", string="Commande d'achat", index=True, groups="purchase.group_purchase_user,base.group_system")
    amount = fields.Monetary(string="Coût", currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    immobilized = fields.Boolean(string="Véhicule immobilisé")
    start_date = fields.Date(string="Date de début d'immobilisation")
    end_date = fields.Date(string="Date de fin d'immobilisation")
    mileage = fields.Float(string="Kilométrage")
    notes = fields.Text(string="Observations")


class SafStockItem(models.Model):
    _name = "saf.stock.item"
    _inherit = ["mail.thread"]
    _description = "Article magasin SAF"
    _order = "name"

    name = fields.Char(string="Désignation de l'article", required=True)
    code = fields.Char(string="Code de l'article")
    category = fields.Selection([("tire", "Pneu"), ("filter", "Filtre"), ("spare", "Pièce de rechange"), ("other", "Autre")], string="Catégorie", required=True)
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    quantity = fields.Float(string="Quantité en stock", default=0)
    minimum_qty = fields.Float(string="Seuil d'alerte", default=0)
    unit = fields.Char(string="Unité de mesure", default="Unité")
    location = fields.Char(string="Emplacement")
    active = fields.Boolean(string="Actif", default=True)
    movement_ids = fields.One2many("saf.stock.move", "item_id", string="Mouvements de stock")


class SafStockMove(models.Model):
    _name = "saf.stock.move"
    _inherit = ["mail.thread"]
    _description = "Mouvement de stock"
    _order = "date desc"

    name = fields.Char(string="Référence du mouvement", required=True)
    date = fields.Date(string="Date", default=fields.Date.context_today, required=True)
    item_id = fields.Many2one("saf.stock.item", string="Article", required=True)
    site_id = fields.Many2one(related="item_id.site_id", string="Site", store=True)
    move_type = fields.Selection([("in", "Entrée"), ("out", "Sortie"), ("adjust", "Ajustement")], string="Type de mouvement", required=True)
    quantity = fields.Float(string="Quantité", required=True)
    vehicle_id = fields.Many2one("saf.vehicle", string="Camion")
    maintenance_id = fields.Many2one("saf.maintenance", string="Intervention d'entretien")
    purchase_order_id = fields.Many2one("purchase.order", string="Commande d'achat", index=True, groups="purchase.group_purchase_user,base.group_system")
    stock_move_id = fields.Many2one("stock.move", string="Mouvement Odoo", index=True, groups="stock.group_stock_user,base.group_system")
    notes = fields.Text(string="Observations")

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            if rec.move_type == "in":
                rec.item_id.quantity += rec.quantity
            elif rec.move_type == "out":
                if rec.item_id.quantity < rec.quantity:
                    raise ValidationError(_("Stock insuffisant pour %s.") % rec.item_id.name)
                rec.item_id.quantity -= rec.quantity
        return records


class SafAccident(models.Model):
    _name = "saf.accident"
    _description = "Accident / incident"
    _inherit = ["mail.thread"]
    _order = "date desc"

    name = fields.Char(string="Intitulé de l'incident", required=True)
    date = fields.Date(string="Date", default=fields.Date.context_today, required=True)
    site_id = fields.Many2one("saf.site", string="Site", required=True)
    vehicle_id = fields.Many2one("saf.vehicle", string="Camion", required=True)
    driver_id = fields.Many2one("saf.driver", string="Chauffeur")
    location = fields.Char(string="Lieu")
    severity = fields.Selection([("minor", "Mineur"), ("major", "Majeur"), ("critical", "Critique")], string="Gravité", default="minor")
    estimated_cost = fields.Monetary(string="Coût estimé", currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    description = fields.Text(string="Description")
    action_taken = fields.Text(string="Mesures prises")
    state = fields.Selection([("open", "Ouvert"), ("in_progress", "En cours de traitement"), ("closed", "Clôturé")], string="Statut", default="open")


class SafHrEvent(models.Model):
    _name = "saf.hr.event"
    _inherit = ["mail.thread"]
    _description = "Événement RH chauffeur / personnel"
    _order = "date desc"

    name = fields.Char(string="Intitulé de l'événement", required=True)
    date = fields.Date(string="Date", default=fields.Date.context_today, required=True)
    driver_id = fields.Many2one("saf.driver", string="Chauffeur")
    event_type = fields.Selection([("absence", "Absence"), ("explanation", "Lettre d'explication"), ("recruitment_request", "Demande d'emploi"), ("recruitment", "Recrutement"), ("resignation", "Démission"), ("other", "Autre")], string="Type d'événement", required=True)
    state = fields.Selection([("draft", "Brouillon"), ("validated", "Validé"), ("rejected", "Rejeté")], string="Statut", default="draft")
    reason = fields.Text(string="Motif")
    attachment_ids = fields.Many2many("ir.attachment", string="Justificatifs")


class SafFinanceEntry(models.Model):
    _name = "saf.finance.entry"
    _description = "Mouvement financier SAF"
    _inherit = ["mail.thread"]
    _order = "date desc"

    name = fields.Char(string="Référence de l'écriture", required=True)
    date = fields.Date(string="Date", default=fields.Date.context_today, required=True)
    site_id = fields.Many2one("saf.site", string="Site")
    entry_type = fields.Selection([("income", "Recette"), ("expense", "Dépense / charge"), ("prefinancing", "Préfinancement"), ("driver_credit", "Créancier chauffeur"), ("shortage", "Manquant"), ("salary", "Salaire")], string="Type d'opération", required=True)
    partner_name = fields.Char(string="Tiers / bénéficiaire")
    amount = fields.Monetary(string="Montant", required=True, currency_field="currency_id")
    payment_method = fields.Selection([("cash", "Caisse"), ("bank", "Banque"), ("mobile", "Paiement mobile"), ("other", "Autre")], string="Mode de paiement")
    account = fields.Selection([("saf", "SAF"), ("socodifa", "SOCODIFA")], string="Entité", default="saf")
    reference = fields.Char(string="Référence de la pièce")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    notes = fields.Text(string="Observations")


class SafInvoice(models.Model):
    _name = "saf.invoice"
    _description = "Facture et créance"
    _inherit = ["mail.thread"]
    _order = "invoice_date desc"

    name = fields.Char(string="Numéro de facture", required=True)
    invoice_date = fields.Date(string="Date de facture", default=fields.Date.context_today, required=True)
    due_date = fields.Date(string="Date d'échéance")
    partner_name = fields.Char(string="Nom du tiers", required=True)
    partner_type = fields.Selection([("customer", "Client / débiteur"), ("supplier", "Fournisseur / créancier")], string="Type de tiers", required=True)
    amount_total = fields.Monetary(string="Montant total", required=True, currency_field="currency_id")
    amount_paid = fields.Monetary(string="Montant réglé", currency_field="currency_id")
    amount_due = fields.Monetary(string="Solde dû", compute="_compute_due", store=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", string="Devise", default=lambda self: self.env.company.currency_id)
    site_id = fields.Many2one("saf.site", string="Site")
    state = fields.Selection([("draft", "Brouillon"), ("open", "En attente"), ("partial", "Partiellement payée"), ("paid", "Payée"), ("cancel", "Annulée")], string="Statut de la facture", default="open")
    account_move_id = fields.Many2one(
        "account.move", string="Facture Odoo", index=True, copy=False,
        domain=[("move_type", "in", ("out_invoice", "in_invoice"))],
        groups="account.group_account_invoice,base.group_system",
    )

    @api.constrains("account_move_id", "partner_type")
    def _check_account_move_type(self):
        for invoice in self:
            if not invoice.account_move_id:
                continue
            expected_type = "out_invoice" if invoice.partner_type == "customer" else "in_invoice"
            if invoice.account_move_id.move_type != expected_type:
                raise ValidationError(_("Le type de la facture Odoo ne correspond pas au type de tiers SAF."))
    @api.depends("amount_total", "amount_paid")
    def _compute_due(self):
        for rec in self:
            rec.amount_due = max(rec.amount_total - rec.amount_paid, 0)


class SafMonthlyReport(models.Model):
    _name = "saf.monthly.report"
    _description = "Rapport mensuel SAF"
    _inherit = ["mail.thread"]
    _order = "date_from desc"

    name = fields.Char(string="Nom du rapport", required=True, default=lambda self: _("Rapport mensuel"))
    date_from = fields.Date(string="Date de début", required=True, default=lambda self: date.today().replace(day=1))
    date_to = fields.Date(string="Date de fin", required=True, default=lambda self: date.today())
    site_ids = fields.Many2many("saf.site", string="Sites", help="Laisser vide pour tous les sites.")
    responsible_id = fields.Many2one("res.users", string="Responsable", default=lambda self: self.env.user)
    state = fields.Selection([("draft", "Brouillon"), ("validated", "Validé")], string="Statut", default="draft", tracking=True)
    indicator_ids = fields.One2many("saf.report.indicator", "report_id", string="Indicateurs")
    notes = fields.Text(string="Observations")

    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        for report in self:
            if report.date_to < report.date_from:
                raise ValidationError(_("La date de fin ne peut pas précéder la date de début."))

    def write(self, vals):
        if vals.get("state") == "validated" and not self.env.user.has_group("saf_management.group_saf_director"):
            raise AccessError(_("Seule la Direction peut valider un rapport."))
        if any(report.state == "validated" for report in self):
            if vals != {"state": "draft"} or not self.env.user.has_group("saf_management.group_saf_director"):
                raise UserError(_("Un rapport validé est verrouillé. La Direction peut le remettre en brouillon."))
        return super().write(vals)

    def unlink(self):
        if any(report.state == "validated" for report in self):
            raise UserError(_("Remettez le rapport en brouillon avant de le supprimer."))
        return super().unlink()

    def action_generate(self):
        Indicator = self.env["saf.report.indicator"]
        for report in self:
            if report.state != "draft":
                raise UserError(_("Seul un rapport en brouillon peut être généré."))
            report.indicator_ids.unlink()
            d1, d2 = report.date_from, report.date_to
            site_domain = [("site_id", "in", report.site_ids.ids)] if report.site_ids else []
            def add(code, label, value, unit="Nombre", note="Calculé depuis les opérations saisies"):
                Indicator.create({"report_id": report.id, "code": code, "label": label, "value": value or 0, "unit": unit, "source_note": note})
            trip_d = [("departure_date", ">=", fields.Datetime.to_datetime(d1)), ("departure_date", "<", fields.Datetime.to_datetime(d2 + relativedelta(days=1)))]
            date_d = [("date", ">=", d1), ("date", "<=", d2)]
            loading_d = [("loading_date", ">=", d1), ("loading_date", "<=", d2)]
            fuel_d = [("date", ">=", d1), ("date", "<=", d2)]
            maint_d = [("date", ">=", d1), ("date", "<=", d2)]
            finance_d = [("date", ">=", d1), ("date", "<=", d2)]
            hr_d = [("date", ">=", d1), ("date", "<=", d2)]
            # 1-17 : chargements, carburant, frontière, bons, entretien et pneus
            loads = self.env["saf.loading"].search(loading_d + site_domain)
            fuels = self.env["saf.fuel"].search(fuel_d + site_domain)
            maint = self.env["saf.maintenance"].search(maint_d + site_domain)
            trips = self.env["saf.trip"].search(trip_d + ([("site_id", "in", report.site_ids.ids)] if report.site_ids else []))
            add("01", "Camions SAF chargés à Abidjan", len(loads.filtered(lambda x: x.site_id.code == "ABJ" and x.account == "saf" and x.is_loaded)))
            add("02", "Camions chargés au compte de SOCODIFA", len(loads.filtered(lambda x: x.account == "socodifa" and x.is_loaded)))
            add("03", "Frais de carburant SAF à Abidjan", sum(fuels.filtered(lambda x: x.site_id.code == "ABJ" and x.account == "saf").mapped("amount")), "Devise")
            add("04", "Décaissements entretien à Abidjan", sum(maint.filtered(lambda x: x.site_id.code == "ABJ").mapped("amount")), "Devise")
            add("05", "Camions SAF ayant franchi Niangoloko", len(trips.filtered(lambda x: x.crossed_niangoloko)))
            add("06", "Camions chargés n'ayant pas franchi Niangoloko", len(loads.filtered(lambda x: x.account == "saf" and x.is_loaded and (not x.trip_id or not x.trip_id.crossed_niangoloko))))
            add("07", "Carburant total consommé par SAF", sum(fuels.filtered(lambda x: x.account == "saf").mapped("liters")), "Litres")
            vouchers = loads.filtered(lambda x: x.is_exit_voucher)
            add("08", "Bons de sortie émis à Ouaga et Bobo", len(vouchers.filtered(lambda x: x.site_id.code in ("OUA", "BOB"))))
            add("09", "Bons émis sans chargement", len(vouchers.filtered(lambda x: not x.is_loaded)))
            add("10", "Valeur totale des bons de sortie", sum(vouchers.mapped("voucher_value")), "Devise")
            add("11", "Valeur des bons sans chargement", sum(vouchers.filtered(lambda x: not x.is_loaded).mapped("voucher_value")), "Devise")
            add("12", "Entretien à Bobo", sum(maint.filtered(lambda x: x.site_id.code == "BOB").mapped("amount")), "Devise")
            add("13", "Entretien à Ouaga", sum(maint.filtered(lambda x: x.site_id.code == "OUA").mapped("amount")), "Devise")
            tire_moves = self.env["saf.stock.move"].search([("date", ">=", d1), ("date", "<=", d2), ("move_type", "=", "out"), ("item_id.category", "=", "tire")] + ([("site_id", "in", report.site_ids.ids)] if report.site_ids else []))
            add("14", "Pneus utilisés à Ouaga", sum(tire_moves.filtered(lambda x: x.site_id.code == "OUA").mapped("quantity")))
            add("15", "Pneus utilisés à Bobo", sum(tire_moves.filtered(lambda x: x.site_id.code == "BOB").mapped("quantity")))
            add("16", "Pneus utilisés à Abidjan", sum(tire_moves.filtered(lambda x: x.site_id.code == "ABJ").mapped("quantity")))
            add("17", "Total pneus utilisés", sum(tire_moves.mapped("quantity")))
            # 18-35 : stocks, vidanges, voyages, soldes, créances, fournisseurs et opérations
            items = self.env["saf.stock.item"].search(site_domain)
            add("18", "Stock de pneus à la clôture (Ouaga et Bobo)", sum(items.filtered(lambda x: x.category == "tire" and x.site_id.code in ("OUA", "BOB")).mapped("quantity")), "Unités", "Stock courant; effectuer l'inventaire à la date de clôture.")
            add("19", "Filtres en entrepôt à Bobo et Ouaga", sum(items.filtered(lambda x: x.category == "filter" and x.site_id.code in ("OUA", "BOB")).mapped("quantity")), "Unités", "Stock courant; inventaire à la date de clôture.")
            add("20", "Nombre de vidanges Mercedes et Sinotruk", len(maint.filtered(lambda x: x.maintenance_type == "oil")))
            add("21", "Voyages locaux des camions SAF", len(trips.filtered(lambda x: x.trip_type == "local")))
            add("22", "Voyages locaux dans les entrepôts SOCODIFA", len(trips.filtered(lambda x: x.trip_type == "local" and x.local_socodifa_warehouse)))
            fin = self.env["saf.finance.entry"].search(finance_d + site_domain)
            add("23", "Soldes caisse et banque SAF à la clôture", sum(fin.filtered(lambda x: x.entry_type == "income" and x.payment_method in ("cash", "bank")).mapped("amount")) - sum(fin.filtered(lambda x: x.entry_type == "expense" and x.payment_method in ("cash", "bank")).mapped("amount")), "Devise", "Solde calculé sur les mouvements saisis; rapprocher avec les relevés.")
            def invoice_value(invoice, value_field):
                move = invoice.account_move_id
                if move:
                    if move.state != "posted":
                        return 0
                    signed_field = "amount_residual_signed" if value_field == "amount_due" else "amount_total_signed"
                    return abs(getattr(move, signed_field))
                return getattr(invoice, value_field)

            def invoice_partner(invoice):
                return invoice.account_move_id.partner_id.name if invoice.account_move_id else invoice.partner_name

            invoices = self.env["saf.invoice"].search([("partner_type", "=", "customer")])
            invoices = invoices.filtered(lambda invoice: invoice_value(invoice, "amount_due") > 0)
            add("24", "Factures impayées SOFAO GROUPE", sum(invoice_value(x, "amount_due") for x in invoices if "SOFAO" in (invoice_partner(x) or "").upper()), "Devise", "Créances ouvertes à la date de génération.")
            add("25", "Factures impayées SOCODIFA", sum(invoice_value(x, "amount_due") for x in invoices if "SOCODIFA" in (invoice_partner(x) or "").upper()), "Devise", "Créances ouvertes à la date de génération.")
            add("26", "Préfinancement SOCODIFA à Ouaga et Abidjan", sum(fin.filtered(lambda x: x.entry_type == "prefinancing" and x.partner_name and "SOCODIFA" in x.partner_name.upper()).mapped("amount")), "Devise")
            add("27", "Facture transport local SOCODIFA", sum(invoice_value(x, "amount_total") for x in invoices if "SOCODIFA" in (invoice_partner(x) or "").upper()), "Devise", "À distinguer par référence/client dans la saisie des factures.")
            add("28", "Factures impayées SITARAIL", sum(invoice_value(x, "amount_due") for x in invoices if "SITARAIL" in (invoice_partner(x) or "").upper()), "Devise")
            add("29", "Factures impayées SONABHY", sum(invoice_value(x, "amount_due") for x in invoices if "SONABHY" in (invoice_partner(x) or "").upper()), "Devise")
            supplier_invoices = self.env["saf.invoice"].search([("partner_type", "=", "supplier")])
            def in_report_period(invoice):
                invoice_date = invoice.account_move_id.invoice_date if invoice.account_move_id else invoice.invoice_date
                return invoice_date and d1 <= invoice_date <= d2 and (not invoice.account_move_id or invoice.account_move_id.state == "posted")
            add("30", "Facture Auto Master du mois", sum(invoice_value(x, "amount_total") for x in supplier_invoices if in_report_period(x) and "AUTO MASTER" in (invoice_partner(x) or "").upper()), "Devise")
            add("31", "Factures cumulées autres fournisseurs", sum(invoice_value(x, "amount_total") for x in supplier_invoices if in_report_period(x)), "Devise")
            add("32", "Nombre de bons SONABHY", sum(fuels.filtered(lambda x: x.supplier == "sonabhy").mapped("voucher_count")))
            add("33", "Camions dépautés / dépotés", len(trips.filtered(lambda x: x.unloaded)))
            add("34", "Camions non dépotés", len(trips.filtered(lambda x: x.state == "done" and not x.unloaded)))
            add("35", "Valeur du stock restant de pièces de rechange", sum(items.filtered(lambda x: x.category == "spare").mapped("quantity")), "Unités", "Quantité de pièces; valorisation à compléter si coûts unitaires disponibles.")
            # Le questionnaire source répète le numéro 35 pour les accidents.
            accidents = self.env["saf.accident"].search(date_d + site_domain)
            drivers = self.env["saf.driver"].search(site_domain)
            hr = self.env["saf.hr.event"].search(hr_d + ([("driver_id.site_id", "in", report.site_ids.ids)] if report.site_ids else []))
            vehicles = self.env["saf.vehicle"].search(site_domain)
            add("35", "Accidents des camions SAF", len(accidents))
            add("36", "Camions SAF immobilisés à la clôture", len(vehicles.filtered(lambda x: x.state in ("maintenance", "stopped"))))
            add("37", "Nombre de chauffeurs SAF", len(drivers.filtered(lambda x: x.state in ("active", "backup"))))
            add("38", "Absences des chauffeurs", len(hr.filtered(lambda x: x.event_type == "absence" and x.state == "validated")))
            add("39", "Lettres d'explication émises", len(hr.filtered(lambda x: x.event_type == "explanation")))
            add("40", "Chauffeurs démissionnés", len(hr.filtered(lambda x: x.event_type == "resignation")))
            add("41", "Chauffeurs sur banc de touche", len(drivers.filtered(lambda x: x.state == "backup")))
            add("42", "Chauffeurs recrutés", len(hr.filtered(lambda x: x.event_type == "recruitment" and x.state == "validated")))
            add("43", "Demandes d'emploi en attente", len(hr.filtered(lambda x: x.event_type == "recruitment_request" and x.state == "draft")))
            add("44", "Camions SAF actifs", len(vehicles.filtered(lambda x: x.active and x.state != "stopped")))
            add("45", "Manquants carburant ou marchandises", sum(fin.filtered(lambda x: x.entry_type == "shortage").mapped("amount")), "Devise")
            add("46", "Créancier total des chauffeurs", sum(drivers.mapped("advance_balance")), "Devise", "Somme des soldes chauffeur enregistrés.")
            add("47", "Salaires payés au personnel", sum(fin.filtered(lambda x: x.entry_type == "salary").mapped("amount")), "Devise")
            charges = sum(fin.filtered(lambda x: x.entry_type == "expense").mapped("amount"))
            add("48", "Charges totales SAF", charges, "Devise")
            revenue = sum(trips.mapped("revenue")) + sum(fin.filtered(lambda x: x.entry_type == "income").mapped("amount"))
            add("49", "Chiffre d'affaires SAF", revenue, "Devise", "Somme des recettes saisies dans les voyages et les mouvements financiers.")
            add("50", "Résultat SAF (CA - charges)", revenue - charges, "Devise")
        return True

    def action_validate(self):
        if not self.env.user.has_group("saf_management.group_saf_director"):
            raise AccessError(_("Seule la Direction peut valider un rapport."))
        if any(len(report.indicator_ids) != 51 for report in self):
            raise UserError(_("Générez les 51 indicateurs avant de valider le rapport."))
        self.write({"state": "validated"})
        return True

    def action_reset_draft(self):
        if not self.env.user.has_group("saf_management.group_saf_director"):
            raise AccessError(_("Seule la Direction peut remettre un rapport en brouillon."))
        self.write({"state": "draft"})
        return True


class SafReportIndicator(models.Model):
    _name = "saf.report.indicator"
    _inherit = ["mail.thread"]
    _description = "Indicateur du rapport SAF"
    _order = "code"

    report_id = fields.Many2one("saf.monthly.report", string="Rapport mensuel", required=True, ondelete="cascade")
    code = fields.Char(string="Code de l'indicateur", required=True)
    label = fields.Char(string="Intitulé de l'indicateur", required=True)
    value = fields.Float(string="Valeur")
    unit = fields.Char(string="Unité")
    source_note = fields.Char(string="Source et observations")

    @api.model_create_multi
    def create(self, vals_list):
        report_ids = [vals.get("report_id") for vals in vals_list if vals.get("report_id")]
        if self.env["saf.monthly.report"].browse(report_ids).filtered(lambda report: report.state == "validated"):
            raise UserError(_("Les indicateurs d'un rapport validé ne peuvent pas être modifiés."))
        return super().create(vals_list)

    def write(self, vals):
        if any(indicator.report_id.state == "validated" for indicator in self):
            raise UserError(_("Les indicateurs d'un rapport validé ne peuvent pas être modifiés."))
        return super().write(vals)

    def unlink(self):
        if any(indicator.report_id.state == "validated" for indicator in self):
            raise UserError(_("Les indicateurs d'un rapport validé ne peuvent pas être supprimés."))
        return super().unlink()


class SaleOrder(models.Model):
    _inherit = "sale.order"

    saf_trip_ids = fields.One2many("saf.trip", "sale_order_id", string="Voyages SAF")


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    saf_fuel_ids = fields.One2many("saf.fuel", "purchase_order_id", string="Opérations carburant SAF")
    saf_maintenance_ids = fields.One2many("saf.maintenance", "purchase_order_id", string="Interventions SAF")
    saf_stock_move_ids = fields.One2many("saf.stock.move", "purchase_order_id", string="Mouvements de stock SAF")


class AccountMove(models.Model):
    _inherit = "account.move"

    saf_invoice_ids = fields.One2many("saf.invoice", "account_move_id", string="Factures SAF")
    saf_trip_ids = fields.Many2many(
        "saf.trip", "saf_trip_account_move_rel", "move_id", "trip_id", string="Voyages SAF",
        domain=[("state", "!=", "cancel")], groups="account.group_account_invoice,base.group_system",
    )
