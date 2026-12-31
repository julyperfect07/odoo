from odoo import models, fields


class FeatureModel(models.Model):
    _name = "feature"
    _description = "Feature Description"

    name = fields.Char(required=True)
