from odoo import models, fields


class ResConfigSettings(models.TransientModel):
        _inherit = 'res.config.settings'



        max_discount_limit = fields.Float(string="Maximum discount limit for a month",
                                   config_parameter='discount_limit.max_discount_limit')