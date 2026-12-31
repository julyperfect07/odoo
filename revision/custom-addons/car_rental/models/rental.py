from odoo import models, fields


class RentalModel(models.Model):
    _name = "rental"
    _description = "Car Rental"
    car_id = fields.Many2one("car", required=True)
    customer_id = fields.Many2one("customer", required=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date()
