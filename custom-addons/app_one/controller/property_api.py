from odoo import http
import json
from odoo.http import request
from urllib.parse import parse_qs


class PropertyApi(http.Controller):
    @http.route("/v1/property", methods=["POST"], type="http", auth="none", csrf=False)
    def post_property(self):
        args = request.httprequest.data.decode()
        vals = json.loads(args)
        if not vals.get("name"):
            return request.make_json_response(
                {
                    "message": "Name is required",
                },
                status=400,
            )

        try:
            res = request.env["property"].sudo().create(vals)
            if res:
                return request.make_json_response(
                    {
                        "message": "Property Created Successfully",
                        "id": res.id,
                        "name": res.name,
                    },
                    status=201,
                )
        except Exception as error:
            return request.make_json_response({"message": error}, status=400)

    @http.route(
        "/v1/property/json", methods=["POST"], type="json", auth="none", csrf=False
    )
    def post_property_json(self):
        args = request.httprequest.data.decode()
        vals = json.loads(args)
        res = request.env["property"].sudo().create(vals)
        if res:
            return [{"message": "Created Successfully"}]

    @http.route(
        "/v1/property/<int:property_id>",
        methods=["PUT"],
        type="http",
        auth="none",
        csrf=False,
    )
    def update_property(self, property_id):
        try:
            property = request.env["property"].sudo().search([("id", "=", property_id)])  # noqa: F821
            if not property:
                return request.make_json_response(
                    {
                        "message": "ID does not exist",
                    },
                    status=404,
                )
            args = request.httprequest.data.decode()
            vals = json.loads(args)
            property.write(vals)
            return request.make_json_response(
                {"message": "Updated Successfully"}, status=200
            )
        except Exception as error:
            return request.make_json_response(
                {
                    "message": error,
                },
                status=400,
            )

    @http.route(
        "/v1/property/<int:property_id>",
        methods=["GET"],
        type="http",
        auth="none",
        csrf=False,
    )
    def fetch_property(self, property_id):
        try:
            property = request.env["property"].sudo().search([("id", "=", property_id)])  # noqa: F821
            if not property:
                return request.make_json_response(
                    {
                        "message": "ID does not exist",
                    },
                    status=404,
                )
            return request.make_json_response(
                {
                    "id": property.id,
                    "name": property.name,
                }
            )
        except Exception as error:
            return request.make_json_response(
                {
                    "message": error,
                },
                status=400,
            )

    @http.route(
        "/v1/property/<int:property_id>",
        methods=["DELETE"],
        type="http",
        auth="none",
        csrf=False,
    )
    def delete_property(self, property_id):
        try:
            property = request.env["property"].sudo().search([("id", "=", property_id)])  # noqa: F821
            if not property:
                return request.make_json_response(
                    {
                        "message": "ID does not exist",
                    },
                    status=404,
                )
            property.unlink()
            return request.make_json_response({"message": "Deleted Successfully"})
        except Exception as error:
            return request.make_json_response(
                {
                    "message": error,
                },
                status=400,
            )

    @http.route(
        "/v1/property/",
        methods=["GET"],
        type="http",
        auth="none",
        csrf=False,
    )
    def fetch_properties(
        self,
    ):
        try:
            params = parse_qs(request.httprequest.query_string.decode("utf-8"))
            property_domain = []
            if params.get("state"):
                property_domain += [("state", "=", params.get("state")[0])]
            properties = request.env["property"].sudo().search(property_domain)  # noqa: F821
            if not properties:
                return request.make_json_response(
                    {
                        "message": "no properties",
                    },
                    status=404,
                )
            return request.make_json_response(
                [
                    {
                        "id": property.id,
                        "name": property.name,
                    }
                    for property in properties
                ]
            )
        except Exception as error:
            return request.make_json_response(
                {
                    "message": error,
                },
                status=400,
            )
