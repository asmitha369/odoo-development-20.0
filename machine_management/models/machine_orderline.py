
from odoo import fields,models,api


class MachineOrderLine(models.Model):
    _name = 'machine.order.line'
    _description = 'Machine Order Line'


    quantity = fields.Float(string='Qty')
    unit_id= fields.Many2one('uom.uom')
    product_id= fields.Many2one('product.product',
                                 string='Product',)
                                # domain="[('id','in',available_product_ids)]",)
    machine_id = fields.Many2one('machine.management')

    service_id = fields.Many2one('machine.service',)



    available_product_ids = fields.Many2many('product.product',
                                             related='service_id.available_product_ids')





