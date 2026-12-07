{  # noqa: B018 (Odoo reads this file as a bare dict, so it can't be assigned)
    "name": "App One",
    "author": "Abood",
    "category": "",
    "version": "17.0.0.1.0",
    "depends": ["base", "sale_management", "account", "mail", "contacts"],
    "data": [
        "views/base_menu.xml",
        "views/property_view.xml",
        "security/ir.model.access.csv",
        "views/owner_view.xml",
        "views/tag_view.xml",
        "views/sale_order_view.xml",
        "views/res_partner_view.xml",
        "views/building_view.xml",
    ],
    "assets": {"web.assets_backend": ["app_one/static/src/css/property.css"]},
    "application": True,
}
