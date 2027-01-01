from odoo import models, fields


class ResPartner(models.Model):
    _inherit = "res.partner"

    driving_license = fields.Char(string="Driving License")
