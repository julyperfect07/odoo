{  # noqa: B018 (Odoo reads this file as a bare dict, so it can't be assigned)
    "name": "Car Rental",
    "author": "Abood",
    "category": "",
    "version": "17.0.0.1.0",
    "depends": ["base", "mail", "contacts"],
    "data": [
        "security/ir.model.access.csv",
        "views/base_menu.xml",
        "views/car_view.xml",
        "views/customer_view.xml",
        "views/feature_view.xml",
        "views/res_partner_view.xml",
        "views/rental_view.xml",
        "data/sequence.xml",
    ],
    "assets": {},
    "application": True,
}
