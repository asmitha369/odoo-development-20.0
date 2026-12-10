from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"



    is_allow_partial_delivery = fields.Boolean(string="Allow Partial Delivery",
                                            )