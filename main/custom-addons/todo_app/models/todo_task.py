from odoo.exceptions import ValidationError

from odoo import _, api, fields, models


class Task(models.Model):
    _name = "todo.task"
    _description = "To-Do Task"
    name = fields.Char(required=True)
    assign_to_id = fields.Many2one("res.partner")
    ref = fields.Char(default="New", readonly=1)
    description = fields.Text()
    due_date = fields.Date()
    # in lines the second argument must match the one 2 many that lists the lines
    line_ids = fields.One2many("todo.line", "task_id")
    estimated_time = fields.Float()
    # computed: sum of the lines' time, recomputed whenever a line's time changes
    total_time = fields.Float(compute="_compute_total_time")
    active = fields.Boolean(default=True)
    is_late = fields.Boolean()

    status = fields.Selection(
        [
            ("new", "New"),
            ("in_progress", "In Progress"),
            ("completed", "Completed"),
            ("closed", "Closed"),
        ],
        default="new",
    )

    # "line_ids.time" = reach through the One2many into each line's time field
    @api.depends("line_ids.time")
    def _compute_total_time(self):
        for rec in self:
            total = 0
            for line in rec.line_ids:
                total += line.time
            rec.total_time = total

    def action_new(self):
        for rec in self:
            rec.status = "new"

    def action_in_progress(self):
        for rec in self:
            rec.status = "in_progress"

    def action_completed(self):
        for rec in self:
            rec.status = "completed"

    @api.constrains("estimated_time", "line_ids")
    def check_total_time(self):
        for rec in self:
            total = 0
            for line in rec.line_ids:
                total += line.time
            if total > rec.estimated_time:
                raise ValidationError(_("Total is bigger than estimated"))

    def action_closed(self):
        for rec in self:
            rec.status = "closed"

    def check_due_date(self):
        task_ids = self.search([("status", "not in", ["closed", "completed"])])

        for rec in task_ids:
            if rec.due_date and rec.due_date < fields.date.today():
                rec.is_late = True

    def create(self, vals):
        res = super().create(vals)

        if res.ref == "New":
            res.ref = self.env["ir.sequence"].next_by_code("todo_sequence")
        return res

    def write(self, vals):
        for rec in self:
            if vals.get("status") != "closed" and (
                rec.status == "closed" or rec.status == "completed"
            ):
                raise ValidationError(_("You can't update when closed or completed"))
        res = super().write(vals)

        return res


class TodoLine(models.Model):
    _name = "todo.line"
    _description = "TodoLine"
    task_id = fields.Many2one("todo.task")
    description = fields.Char()
    date = fields.Date()
    time = fields.Float()
