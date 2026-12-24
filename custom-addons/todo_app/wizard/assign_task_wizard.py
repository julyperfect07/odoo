from odoo import fields, models


class AssignModel(models.TransientModel):
    _name = "assign"
    _description = "assign to model"

    task_ids = fields.Many2many(
        "todo.task", default=lambda self: self.env.context.get("active_ids")
    )
    assign_to_id = fields.Many2one("res.partner")

    def action_confirm(self):
        self.task_ids.write({"assign_to_id": self.assign_to_id.id})
