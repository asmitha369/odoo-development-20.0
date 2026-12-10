from odoo import  fields, models


class MachineTypes(models.Model):
    _name = 'machine.types'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Machine Types'

    name = fields.Char(string="Machine Type", required=True)

