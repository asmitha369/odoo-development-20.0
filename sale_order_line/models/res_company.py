from odoo import fields,models


class ResCompany(models.Model):
    _inherit = "res.company"


    is_order_line_wise_invoicing= fields.Boolean(
                string="order line wise invoicing",)