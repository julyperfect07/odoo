from odoo import http
import json
from odoo.http import request


class PropertyApi(http.Controller):
    @http.route("/v1/property", methods=["POST"], type="http", auth="none", csrf=False)
    def post_property(self):
        args = request.httprequest.data.decode()
        vals = json.loads(args)
        res = request.env["property"].sudo().create(vals)
        if res:
            return request.make_json_response(
                {"message": "Property Created Successfully"}, status=200
            )
