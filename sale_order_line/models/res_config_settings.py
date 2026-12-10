from odoo import models, fields


class ResConfigSettings(models.TransientModel):
     _inherit = 'res.config.settings'




     is_order_line_wise_invoicing = fields.Boolean(
          string="order line wise invoicing",
          related="company_id.is_order_line_wise_invoicing",readonly=False,
         )


