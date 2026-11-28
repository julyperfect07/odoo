from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    property_id = fields.Many2one("property")

    # first method
    # price = fields.Float(compute="_compute_price", store=1)

    # @api.depends("property_id")
    # def _compute_price(self):
    #     for rec in self:
    #         rec.price = rec.property_id.selling_price

    # second method
    price = fields.Float(related="property_id.selling_price")
