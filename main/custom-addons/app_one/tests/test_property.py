from odoo.tests.common import TransactionCase


class TestProperty(TransactionCase):
    def setUp(self, *args, **kwargs):
        super(TestProperty, self).setUp()

        self.property_01_record = self.env["property"].create(
            {
                "ref": "PRT1000",
                "name": "Property 1",
                "description": "Property 1 description",
                "postcode": "1010",
                "date_availability": "2026-12-15",
                "expected_price": 10000,
                "selling_price": 12000,
                "bedrooms": 3,
                "living_area": 120,
                "facades": 2,
                "garden": True,
                "garden_area": 50,
                "garden_orientation": "north",
            }
        )

        def test_01_property_values(self):
            property_id = self.property_01_record
            self.assertRecordValues(
                property_id,
                [
                    {
                        "ref": "PRT1000",
                        "name": "Property 1",
                        "description": "Property 1 description",
                        "postcode": "1010",
                        "date_availability": "2026-12-15",
                        "expected_price": 10000,
                        "selling_price": 12000,
                        "bedrooms": 3,
                        "living_area": 120,
                        "facades": 2,
                        "garden": True,
                        "garden_area": 50,
                        "garden_orientation": "north",
                    }
                ],
            )
