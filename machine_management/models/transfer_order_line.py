from odoo import models, fields


class TransferOrderLine(models.Model):
    _name='transfer.order.line'


    product1_id= fields.Many2one('product.product',
                                     string='Product')
    customer1_id = fields.Many2one('res.partner',string='Customer')
    invoice_id = fields.Many2one('account.move', string='Invoice', )
    transfer_id = fields.Many2one('machine.transfers')
