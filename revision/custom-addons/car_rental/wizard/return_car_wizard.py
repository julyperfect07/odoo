from odoo import models, fields


class ReturnCarWizard(models.TransientModel):
    _name = "return.car.wizard"
    _description = "Return Car Wizard"
    rental_id = fields.Many2one("rental", required=True)
    note = fields.Char(required=True)

    def action_confirm(self):
        self.rental_id.is_returned = True
        self.rental_id.return_note = self.note
        self.rental_id.is_late = False
        self.rental_id.car_id.state = "available"
