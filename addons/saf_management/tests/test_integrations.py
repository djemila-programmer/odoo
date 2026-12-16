from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "saf_integration")
class TestSafIntegrations(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.site = cls.env["saf.site"].create({"name": "Site integration", "code": "TEST-INT"})
        cls.vehicle = cls.env["saf.vehicle"].create({"name": "INT-001", "site_id": cls.site.id})
        cls.driver = cls.env["saf.driver"].create({"name": "Chauffeur integration", "site_id": cls.site.id})
        cls.partner = cls.env["res.partner"].create({
            "name": "Partenaire integration",
            "supplier_rank": 1,
            "customer_rank": 1,
        })

    def test_sale_order_links_to_logistics_trip(self):
        order = self.env["sale.order"].create({"partner_id": self.partner.id})
        trip = self.env["saf.trip"].create({
            "name": "Voyage lié",
            "vehicle_id": self.vehicle.id,
            "driver_id": self.driver.id,
            "site_id": self.site.id,
            "sale_order_id": order.id,
        })

        self.assertIn(trip, order.saf_trip_ids)

    def test_purchase_order_links_to_saf_operations(self):
        order = self.env["purchase.order"].create({"partner_id": self.partner.id})
        fuel = self.env["saf.fuel"].create({
            "name": "Carburant lié",
            "site_id": self.site.id,
            "purchase_order_id": order.id,
        })
        maintenance = self.env["saf.maintenance"].create({
            "name": "Entretien lié",
            "site_id": self.site.id,
            "vehicle_id": self.vehicle.id,
            "maintenance_type": "service",
            "purchase_order_id": order.id,
        })

        self.assertIn(fuel, order.saf_fuel_ids)
        self.assertIn(maintenance, order.saf_maintenance_ids)

    def test_account_move_links_to_saf_invoice_and_trip(self):
        move = self.env["account.move"].create({
            "move_type": "out_invoice",
            "partner_id": self.partner.id,
        })
        invoice = self.env["saf.invoice"].create({
            "name": "Facture SAF liée",
            "partner_name": self.partner.name,
            "partner_type": "customer",
            "amount_total": 100,
            "account_move_id": move.id,
        })
        trip = self.env["saf.trip"].create({
            "name": "Voyage facturé",
            "vehicle_id": self.vehicle.id,
            "driver_id": self.driver.id,
            "site_id": self.site.id,
            "invoice_ids": [(4, move.id)],
        })

        self.assertIn(invoice, move.saf_invoice_ids)
        self.assertIn(trip, move.saf_trip_ids)

    def test_account_move_type_must_match_saf_invoice(self):
        move = self.env["account.move"].create({
            "move_type": "in_invoice",
            "partner_id": self.partner.id,
        })

        with self.assertRaises(ValidationError):
            self.env["saf.invoice"].create({
                "name": "Type incorrect",
                "partner_name": self.partner.name,
                "partner_type": "customer",
                "amount_total": 100,
                "account_move_id": move.id,
            })
