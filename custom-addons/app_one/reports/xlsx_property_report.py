from ast import literal_eval
from odoo import http
from odoo.http import request
import io
import xlsxwriter


class XlsxPropertyReport(http.Controller):
    @http.route(
        "/property/excel/report/<string:property_ids>", type="http", auth="user"
    )
    def download_property_excel_report(self, property_ids):
        properties = request.env["property"].browse(literal_eval(property_ids))
        output = io.BytesIO()
        # add excel work book in memory
        workbook = xlsxwriter.Workbook(output, {"in_memory": True})
        # add worksheet based on the workbook
        worksheet = workbook.add_worksheet("Properties")
        # for formatting the header
        header_format = workbook.add_format(
            {"bold": True, "bg_color": "#d3d3d3", "border": 1, "align": "center"}
        )
        string_format = workbook.add_format({"border": 1, "align": "center"})
        price_format = workbook.add_format(
            {"num_format": "#,##0.00", "border": 1, "align": "center"}
        )
        headers = ["Name", "Postcode", "Selling Price", "Garden"]
        for col_num, header in enumerate(headers):
            worksheet.write(0, col_num, header, header_format)
        row_num = 1
        for property in properties:
            worksheet.write(row_num, 0, property.name, string_format)
            worksheet.write(row_num, 1, property.postcode, string_format)
            worksheet.write(row_num, 2, property.selling_price, price_format)
            worksheet.write(
                row_num, 3, "Yes" if property.garden else "No", string_format
            )
            row_num += 1
        workbook.close()
        output.seek(0)

        file_name = "Property report.xlsx"

        return request.make_response(
            output.getvalue(),
            headers=[
                ("Content-Disposition", f"attachment; filename={file_name}"),
                (
                    "Content-type",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                ),
            ],
        )
