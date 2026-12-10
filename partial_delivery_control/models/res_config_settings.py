from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    approval_users = fields.Many2many('res.users',
                    string="approval users",
                    related="company_id.approval_users",readonly=False)