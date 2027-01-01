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
    is_late = fields.Boolean()
    is_returned = fields.Boolean()
    return_note = fields.Char()

    @api.model_create_multi
    def create(self, vals):
        for val in vals:
            val["ref"] = self.env["ir.sequence"].next_by_code("rental_seq")

        return super().create(vals)

    def check_late_rentals(self):
        late_rentals = self.search(
            [
                ("end_date", "<", fields.Date.today()),
                ("is_returned", "=", False),
            ]
        )
        for rec in late_rentals:
            rec.is_late = True

    def action_open_return_wizard(self):
        action = self.env["ir.actions.actions"]._for_xml_id(
            "car_rental.return_car_wizard_action"
        )
        action["context"] = {"default_rental_id": self.id}
        return action
