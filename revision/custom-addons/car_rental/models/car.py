from odoo import models, fields


class CarModel(models.Model):
    _name = "car"
    _description = "Car"

    name = fields.Char(required=True)
    plate_number = fields.Char(required=True)
    description = fields.Text()
    year = fields.Integer()
    daily_price = fields.Float()
    purchase_date = fields.Date()
    has_gps = fields.Boolean()
