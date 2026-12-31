from odoo import fields, models


class Building(models.Model):
    _name = "building"
    _description = "Building Record"
    _inherit = ["mail.thread", "mail.activity.mixin"]  # noqa: RUF012
    # _rec_name = "code"
    number = fields.Integer()
    code = fields.Char()
    description = fields.Text()
    # same behavior as the _rec_name
    name = fields.Char()
    # name , active (archives records)are both reserved fields in odoo, so they will be used by default in the tree view and form view
    active = fields.Boolean(default=True)
