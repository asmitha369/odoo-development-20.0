from odoo import fields, models

class MachineTag(models.Model):
    _name = 'machine.tag'
    _description = 'Machine Tag'
    _inherit = ['mail.thread']


    name = fields.Char(string='Machine Tag',required=True,tracking=True)
    color_tag = fields.Integer()



