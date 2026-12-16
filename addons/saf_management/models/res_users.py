# -*- coding: utf-8 -*-
from odoo import fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    def saf_is_admin(self):
        """Vrai si l'utilisateur est administrateur de l'application SAF."""
        self.ensure_one()
        return self.has_group('saf_management.group_saf_admin')
