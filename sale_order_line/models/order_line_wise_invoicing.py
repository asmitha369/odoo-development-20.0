from odoo import api, fields, models,Command


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'



    order_state=fields.Selection(
        related='order_id.state'
    )

    is_line_invoicing= fields.Boolean(
        compute='_compute_is_line_invoicing',
    )

    @api.depends('order_id.company_id.is_order_line_wise_invoicing')
    def _compute_is_line_invoicing(self):
        """To compute is_line_invoicing field value """
        for line in self:
            line.write({ 'is_line_invoicing':
                line.order_id.company_id.is_order_line_wise_invoicing
                         })


    def create_invoice_line_wise(self):
        """To create invoice on each order line """
        param = self.company_id.is_order_line_wise_invoicing
        if param:
            for line in self:
                order = line.order_id
                if line.qty_to_invoice <= 0:
                    continue
                invoice_values = order._prepare_invoice()
                invoice_values.update({
                    'invoice_line_ids': [
                        Command.create(line._prepare_invoice_line())
                    ]
                })

                invoice = self.env['account.move'].create(invoice_values)
                return {
                        'type': 'ir.actions.act_window',
                        'name': 'Customer Invoice',
                        'res_model': 'account.move',
                        'view_mode': 'form',
                        'res_id': invoice.id,
                        'target': 'current',
                    }