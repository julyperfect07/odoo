from odoo import models, fields


class CustomerModel(models.Model):
    _name = "customer"
    _description = "Customer Description"
    name = fields.Char(required=True)
    phone = fields.Char()
    address = fields.Char()
    car_ids = fields.One2many("car", "customer_id")
