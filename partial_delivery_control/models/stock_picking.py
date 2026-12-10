from odoo import fields, models, api


class StockPicking(models.Model):
    _inherit = 'stock.picking'



    state=fields.Selection([
        ('draft', 'Draft'),
        ('waiting', 'Waiting Another Operation'),
        ('confirmed', 'Waiting'),
        ('assigned', 'Ready'),
        ('approval', 'Approval'),
        ('done', 'Done'),
        ('cancel', 'Cancelled'),
    ])

    def button_validate(self):
        self.ensure_one()




