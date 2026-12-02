from odoo import fields, models


class Task(models.Model):
    _name = "todo.task"
    _description = "To-Do Task"
    name = fields.Char(required=True)
    assign_to_id = fields.Many2one("res.partner")
    description = fields.Text()
    due_date = fields.Date()
    status = fields.Selection(
        [
            ("new", "New"),
            ("in_progress", "In Progress"),
            ("completed", "Completed"),
        ],
        default="new",
    )

    def action_new(self):
        for rec in self:
            rec.status = "new"

    def action_in_progress(self):
        for rec in self:
            rec.status = "in_progress"

    def action_completed(self):
        for rec in self:
            rec.status = "completed"
