from datetime import timedelta

import requests
from odoo.exceptions import ValidationError

from odoo import api, fields, models


class property(models.Model):
    _name = "property"
    _description = "Property Record"
    # odoo supports multiple inheritance
    _inherit = ["mail.thread", "mail.activity.mixin"]  # noqa: RUF012
    name = fields.Char(required=1, default="New", size=10, translate=True)
    ref = fields.Char(default="New", readonly=1)
    description = fields.Text(tracking=1)
    postcode = fields.Char(required=1)
    date_availability = fields.Date(tracking=1)
    expected_price = fields.Float()
    selling_price = fields.Float()
    expected_selling_date = fields.Date(tracking=1)
    is_late = fields.Boolean()
    diff = fields.Float(compute="_compute_diff", store=1, readonly=0)
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean(groups="app_one.property_manager_group")
    garden = fields.Boolean()
    garden_area = fields.Integer()
    owner_id = fields.Many2one("owner")
    owner_phone = fields.Char(related="owner_id.phone", readonly=0)
    owner_address = fields.Char(related="owner_id.address", readonly=0)
    garden_orientation = fields.Selection(
        [
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ],
        default="north",
    )
    active = fields.Boolean(default=True)
    create_time = fields.Datetime(default=fields.Datetime.now)
    next_time = fields.Datetime(compute="_compute_next_time")
    tag_ids = fields.Many2many("tag")
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("pending", "Pending"),
            ("sold", "Sold"),
            ("closed", "Closed"),
        ],
        default="draft",
    )

    line_ids = fields.One2many("property.line", "property_id")

    _sql_constraints = [  # noqa: RUF012
        # constraint name , constraint(column), error message
        ("unique_name", "unique(name)", "This name exists")
    ]

    @api.depends("create_time")
    def _compute_next_time(self):
        for rec in self:
            if rec.create_time:
                rec.next_time = rec.create_time + timedelta(hours=6)
            else:
                rec.next_time = False

    @api.constrains("bedrooms")
    def _check_bedrooms(self):
        for rec in self:
            if rec.bedrooms <= 0:
                raise ValidationError("Please add a valid value")

    def action_draft(self):
        for rec in self:
            rec.create_history_record(rec.state, "draft")
            rec.state = "draft"

    def action_pending(self):
        for rec in self:
            rec.create_history_record(rec.state, "pending")

            rec.state = "pending"

    def action_sold(self):
        for rec in self:
            rec.create_history_record(rec.state, "sold")

            rec.state = "sold"

    def action_closed(self):
        for rec in self:
            rec.create_history_record(rec.state, "closed")

            rec.state = "closed"

    # it can be triggred from the local fields views and other realtion
    # returns real record
    @api.depends("expected_price", "selling_price", "owner_id.phone")
    def _compute_diff(self):
        for rec in self:
            rec.diff = rec.expected_price - rec.selling_price

    # it can be triggred from the local fields views
    # returns sudeo record
    @api.onchange("expected_price")
    def _onchange_expected_price(self):
        for rec in self:
            print("inside onchange")

            return {
                "warning": {
                    "title": "warning",
                    "message": "negative value",
                    "type": "notification",
                }
            }

    def action(self):
        # access any info by the name in debug mood
        # company info
        print(self.env.company)
        print(self.env.company.name)
        print(self.env.company.id)
        # logged in user info
        print(self.env.uid)
        print(self.env.user.id)
        print(self.env.user.email)
        print(self.env.user.name)

        print(self.env.context)
        print(self.env.cr)
        # access model in the app and do operations on it
        print(self.env["owner"].create({"name": "name1", "phone": "1111"}))
        print(self.env["owner"].search([]))

    # u dont have to loop on the self because it doesnt hold the record it holds the model
    def check_expected_selling_date(self):
        property_ids = self.search([])

        for rec in property_ids:
            if (
                rec.expected_selling_date
                and rec.expected_selling_date < fields.date.today()
            ):
                rec.is_late = True

    def create_history_record(self, old_state, new_state, reason=""):
        for rec in self:
            rec.env["property.history"].create(
                {
                    "user_id": rec.env.uid,
                    "property_id": rec.id,
                    "old_state": old_state,
                    "new_state": new_state,
                    "reason": reason or "",
                    # magic tubles (0 => create new , 0 => edit nothing , {values})
                    "line_ids": [
                        (0, 0, {"description": line.description, "area": line.area})
                        for line in rec.line_ids
                    ],
                }
            )

    def get_properties(self):
        payload = dict()
        try:
            response = requests.get("http://127.0.0.1:8069/v1/property", data=payload)
            if response:
                return response.content
        except Exception as error:
            raise ValidationError(str(error))

    def action_open_related_owner(self):
        action = self.env["ir.actions.actions"]._for_xml_id("app_one.owner_action")
        view_id = self.env.ref("app_one.owner_view_form").id
        action["res_id"] = self.owner_id.id
        action["views"] = [[view_id, "form"]]

        return action

    def action_open_change_state_wizard(self):
        action = self.env["ir.actions.actions"]._for_xml_id(
            "app_one.change_state_wizard_action"
        )

        action["context"] = {"default_property_id": self.id}
        return action

    # # Create
    # @api.model_create_multi
    # def create(self, vals):
    #     res = super().create(vals)
    #     print("Inside create method ")
    #     return res

    # # Read
    # @api.model
    # def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
    #     res = super()._search(
    #         domain, offset=0, limit=None, order=None, access_rights_uid=None
    #     )

    #     print("Inside Read")
    #     return res

    # # Update
    # def write(self, vals):
    #     res = super().write(vals)
    #     print("Inside Write")
    #     return res

    # # Delete
    # def unlink(self):
    #     res = super().unlink()
    #     print("Inside Delete")
    #     return res
    @api.model
    def create(self, vals):
        res = super(property, self).create(vals)

        if res.ref == "New":
            res.ref = self.env["ir.sequence"].next_by_code("property_seq")
        return res

    def property_xlsx_report(self):
        return {
            "type": "ir.actions.act_url",
            "url": f"/property/excel/report/{self.env.context.get('active_ids')}",
            "target": "new",
        }


class PropertyLine(models.Model):
    _name = "property.line"

    property_id = fields.Many2one("property")
    area = fields.Float()
    description = fields.Char()
