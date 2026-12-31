from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CarModel(models.Model):
    _name = "car"
    _description = "Car"
    _inherit = ["mail.thread", "mail.activity.mixin"]  # noqa: RUF012
    _sql_constraints = [  # noqa: RUF012
        ("unique_plate", "unique(plate_number)", "Plate number Must be unique")
    ]
    name = fields.Char(required=True)
    plate_number = fields.Char(required=True)
    description = fields.Text()
    year = fields.Integer()
    daily_price = fields.Float(tracking=True)
    purchase_date = fields.Date()
    has_gps = fields.Boolean()
    customer_id = fields.Many2one("customer")
    active = fields.Boolean(default=True)
    customer_phone = fields.Char(related="customer_id.phone")
    feature_ids = fields.Many2many("feature")
    rental_ids = fields.One2many("rental", "car_id")
    state = fields.Selection(
        [
            ("available", "Available"),
            ("rented", "Rented"),
            ("maintenance", "Maintenance"),
            ("retired", "Retired"),
        ],
        default="available",
        tracking=True,
    )
    weekly_price = fields.Float(compute="_check_weekly_price")

    @api.constrains("daily_price")
    def _check_daily_price(self):
        for rec in self:
            if rec.daily_price <= 0:
                raise ValidationError("Price must be greater than 0")

    @api.depends("daily_price")
    def _check_weekly_price(self):
        for rec in self:
            rec.weekly_price = 7 * rec.daily_price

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
