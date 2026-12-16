from odoo import Command
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSafCore(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.site = cls.env["saf.site"].create({
            "name": "Site de test SAF",
            "code": "TEST-CORE",
        })
        cls.vehicle = cls.env["saf.vehicle"].create({
            "name": "TEST-CORE-001",
            "site_id": cls.site.id,
        })
        cls.driver = cls.env["saf.driver"].create({
            "name": "Chauffeur de test",
            "site_id": cls.site.id,
        })
        base_user = cls.env.ref("base.group_user").id
        saf_user = cls.env.ref("saf_management.group_saf_user").id
        saf_director = cls.env.ref("saf_management.group_saf_director").id
        cls.user = cls.env["res.users"].with_context(no_reset_password=True).create({
            "name": "Utilisateur SAF de test",
            "login": "saf_core_test_user",
            "group_ids": [Command.set([base_user, saf_user])],
        })
        cls.director = cls.env["res.users"].with_context(no_reset_password=True).create({
            "name": "Direction SAF de test",
            "login": "saf_core_test_director",
            "group_ids": [Command.set([base_user, saf_director])],
        })

    def test_trip_arrival_cannot_precede_departure(self):
        with self.assertRaises(ValidationError):
            self.env["saf.trip"].create({
                "vehicle_id": self.vehicle.id,
                "driver_id": self.driver.id,
                "site_id": self.site.id,
                "departure_date": "2025-03-02 12:00:00",
                "arrival_date": "2025-03-02 11:00:00",
            })

    def test_monthly_report_generates_all_51_questionnaire_rows(self):
        report = self.env["saf.monthly.report"].create({
            "name": "Rapport de test",
            "date_from": "2025-03-01",
            "date_to": "2025-03-31",
            "site_ids": [Command.set([self.site.id])],
        })

        report.action_generate()

        self.assertEqual(len(report.indicator_ids), 51)
        duplicate_35 = report.indicator_ids.filtered(lambda line: line.code == "35")
        self.assertEqual(len(duplicate_35), 2)
        self.assertEqual(
            set(duplicate_35.mapped("label")),
            {"Valeur du stock restant de pièces de rechange", "Accidents des camions SAF"},
        )
        turnover = report.indicator_ids.filtered(lambda line: line.code == "49")
        result = report.indicator_ids.filtered(lambda line: line.code == "50")
        self.assertEqual(turnover.label, "Chiffre d'affaires SAF")
        self.assertEqual(result.value, turnover.value)

    def test_monthly_report_rejects_reversed_period(self):
        with self.assertRaises(ValidationError):
            self.env["saf.monthly.report"].create({
                "name": "Période invalide",
                "date_from": "2025-03-02",
                "date_to": "2025-03-01",
            })

    def test_only_director_can_validate_and_validated_report_is_locked(self):
        report = self.env["saf.monthly.report"].create({
            "name": "Rapport à valider",
            "date_from": "2025-03-01",
            "date_to": "2025-03-31",
        })
        report.action_generate()

        with self.assertRaises(AccessError):
            report.with_user(self.user).action_validate()
        with self.assertRaises(AccessError):
            report.with_user(self.user).write({"state": "validated"})
        report.with_user(self.director).action_validate()
        self.assertEqual(report.state, "validated")

        with self.assertRaises(UserError):
            report.write({"notes": "Modification interdite"})
        with self.assertRaises(UserError):
            report.indicator_ids[:1].write({"value": 99})
        with self.assertRaises(UserError):
            report.unlink()

        report.with_user(self.director).action_reset_draft()
        report.write({"notes": "Correction autorisée après réouverture"})
        self.assertEqual(report.state, "draft")

    def test_report_cannot_be_validated_before_generation(self):
        report = self.env["saf.monthly.report"].create({
            "name": "Rapport sans indicateurs",
            "date_from": "2025-03-01",
            "date_to": "2025-03-31",
        })

        with self.assertRaises(UserError):
            report.with_user(self.director).action_validate()

        report.action_generate()
        report.indicator_ids[:1].unlink()
        with self.assertRaises(UserError):
            report.with_user(self.director).action_validate()
