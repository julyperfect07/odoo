from odoo import models, fields, api


class RentalModel(models.Model):
    _name = "rental"
    _description = "Car Rental"
    _rec_name = "ref"
    ref = fields.Char(default="New", readonly=True)
    car_id = fields.Many2one("car", required=True)
    customer_id = fields.Many2one("customer", required=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date()

    @api.model_create_multi
    def create(self, vals):
        for val in vals:
            val["ref"] = self.env["ir.sequence"].next_by_code("rental_seq")

        return super().create(vals)
