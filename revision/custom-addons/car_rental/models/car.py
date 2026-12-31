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
    customer_id = fields.Many2one("customer")
    feature_ids = fields.Many2many("feature")
    state = fields.Selection(
        [
            ("available", "Available"),
            ("rented", "Rented"),
            ("maintenance", "Maintenance"),
            ("retired", "Retired"),
        ],
        default="available",
    )

    def action_rented(self):
        for rec in self:
            rec.state = "rented"

    def action_maintenance(self):
        for rec in self:
            rec.state = "maintenance"

    def action_retired(self):
        for rec in self:
            rec.state = "retired"

    def action_available(self):
        for rec in self:
            rec.state = "available"
