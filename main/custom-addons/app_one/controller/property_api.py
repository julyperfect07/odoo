import json
from math import ceil
from urllib.parse import parse_qs

from odoo.http import request

from odoo import http


def invalid_response(error, status=400):
    request_body = {"error": error}
    return request.make_json_response(request_body, status=status)


def valid_response(data, status=200, pagination_info=None):
    request_body = {"message": "Successful", "data": data}
    if pagination_info:
        request_body["pagination"] = pagination_info

    return request.make_json_response(
        request_body,
        status=status,
    )


class PropertyApi(http.Controller):
    # @http.route("/v1/property", methods=["POST"], type="http", auth="none", csrf=False)
    # def post_property(self):
    #     args = request.httprequest.data.decode()
    #     vals = json.loads(args)
    #     if not vals.get("name"):
    #         return request.make_json_response(
    #             {
    #                 "message": "Name is required",
    #             },
    #             status=400,
    #         )

    #     try:
    #         res = request.env["property"].sudo().create(vals)
    #         if res:
    #             return request.make_json_response(
    #                 {
    #                     "message": "Property Created Successfully",
    #                     "id": res.id,
    #                     "name": res.name,
    #                 },
    #                 status=201,
    #             )
    #     except Exception as error:
    #         return request.make_json_response({"message": error}, status=400)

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
            # res = request.env["property"].sudo().create(vals)
            cr = request.env.cr
            # name is translatable, so its column stores JSON: {"en_US": "..."}
            vals["name"] = json.dumps({"en_US": vals["name"]})
            columns = ", ".join(vals.keys())
            values = ", ".join(["%s"] * len(vals))
            query = f"""INSERT INTO property ({columns}) VALUES ({values}) RETURNING id , name"""
            cr.execute(query, tuple(vals.values()))
            res = cr.fetchone()
            if res:
                return request.make_json_response(
                    {
                        "message": "Property Created Successfully",
                        "id": res[0],
                        "name": res[1],
                    },
                    status=201,
                )
        except Exception as error:
            # a SQL error breaks the transaction; roll back so Odoo can finish the request
            request.env.cr.rollback()
            return request.make_json_response({"message": str(error)}, status=400)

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
                return invalid_response(
                    "ID does not exist",
                    status=404,
                )
            args = request.httprequest.data.decode()
            vals = json.loads(args)
            property.write(vals)
            return request.make_json_response(
                {"message": "Updated Successfully"}, status=200
            )
        except Exception as error:
            return invalid_response(str(error), status=400)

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
                return invalid_response("ID does not exist", status=404)
            return valid_response(
                {
                    "id": property.id,
                    "name": property.name,
                },
                status=200,
            )
        except Exception as error:
            return invalid_response(str(error), status=400)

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
            page = offset = None
            limit = 5
            if params:
                if params.get("limit"):
                    limit = int(params.get("limit")[0])
                if params.get("page"):
                    page = int(params.get("page")[0])

            if page:
                offset = (page * limit) - limit
            if params.get("state"):
                property_domain += [("state", "=", params.get("state")[0])]
            properties = (
                request.env["property"]
                .sudo()
                .search(property_domain, offset=offset, limit=limit, order="id desc")
            )  # noqa: F821
            properties_count = (
                request.env["property"].sudo().search_count(property_domain)
            )  # noqa: F821
            if not properties:
                return invalid_response("no properties", status=404)
            return valid_response(
                [
                    {
                        "id": property.id,
                        "name": property.name,
                    }
                    for property in properties
                ],
                pagination_info={
                    "page": page if page else 1,
                    "limit": limit,
                    "pages": ceil(properties_count / limit) if limit else 1,
                    "count": properties_count,
                },
                status=200,
            )
        except Exception as error:
            return invalid_response(str(error), status=400)
