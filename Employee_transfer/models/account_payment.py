from odoo import api, fields, models, tools


class AccountPayment(models.Model):
    _inherit = 'account.payment'


    employee_transfer_id = fields.Many2one('employee.transfer')