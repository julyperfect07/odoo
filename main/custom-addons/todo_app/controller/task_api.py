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


class TaskApi(http.Controller):
    @http.route("/v1/task", methods=["POST"], type="http", auth="none", csrf=False)
    def post_task(self):
        args = request.httprequest.data.decode()
        vals = json.loads(args)
        if not vals.get("name"):
            return invalid_response("Name is required", 400)
        try:
            res = request.env["todo.task"].sudo().create(vals)
            if res:
                return valid_response(
                    {"id": res.id, "name": res.name, "ref": res.ref}, 201
                )

        except Exception as error:
            return invalid_response(error, 400)

    @http.route(
        "/v1/task/<int:task_id>",
        methods=["GET"],
        type="http",
        auth="none",
        csrf=False,
    )
    def fetch_task(self, task_id):
        try:
            task = request.env["todo.task"].sudo().search([("id", "=", task_id)])
            if not task:
                return invalid_response("ID does not exist", status=404)
            return valid_response(
                {"id": task.id, "name": task.name, "ref": task.ref}, 200
            )

        except Exception as error:
            return invalid_response(error, 400)

    @http.route(
        "/v1/task",
        methods=["GET"],
        type="http",
        auth="none",
        csrf=False,
    )
    def fetch_tasks(self):
        try:
            params = parse_qs(request.httprequest.query_string.decode("utf-8"))
            domain_search = []
            page = offset = None
            limit = 5
            if params:
                if params.get("page"):
                    page = int(params.get("page")[0])
                if params.get("limit"):
                    limit = int(params.get("limit")[0])
            if page:
                offset = (page * limit) - limit
            if params.get("status"):
                domain_search += [("status", "=", params.get("status")[0])]
            tasks = (
                request.env["todo.task"]
                .sudo()
                .search(domain_search, offset=offset, limit=limit, order="id desc")
            )
            task_count = request.env["todo.task"].sudo().search_count(domain_search)
            if not tasks:
                return invalid_response("no tasks", 404)
            return valid_response(
                [
                    {
                        "id": task.id,
                        "name": task.name,
                    }
                    for task in tasks
                ],
                pagination_info={
                    "page": page if page else 1,
                    "limit": limit,
                    "pages": ceil(task_count / limit) if limit else 1,
                    "count": task_count,
                },
                status=200,
            )
        except Exception as error:
            return invalid_response(error, 400)

    @http.route(
        "/v1/task/<int:task_id>",
        methods=["PUT"],
        type="http",
        auth="none",
        csrf=False,
    )
    def update_task(self, task_id):
        try:
            task = request.env["todo.task"].sudo().search([("id", "=", task_id)])
            if not task:
                return invalid_response("No id found", status=404)
            args = request.httprequest.data.decode()
            vals = json.loads(args)
            task.write(vals)
            return valid_response({"id": task.id, "name": task.name}, status=200)

        except Exception as error:
            return invalid_response(error, 400)

    @http.route(
        "/v1/task/<int:task_id>",
        methods=["DELETE"],
        type="http",
        auth="none",
        csrf=False,
    )
    def delete_task(self, task_id):
        try:
            task = request.env["todo.task"].sudo().search([("id", "=", task_id)])
            if not task:
                return invalid_response("No id found", status=404)
            task.unlink()
            return valid_response("Deleted Successfully", 200)
        except Exception as error:
            return invalid_response(error, 400)
