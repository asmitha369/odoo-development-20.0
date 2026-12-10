from dateutil.relativedelta import relativedelta

from odoo import fields, models, api



class SaleOrder(models.Model):
    _inherit = "sale.order"



    def action_confirm(self):
        """To set warning if the maximum discount limit of the month is exceeded."""
        limit = self.env['ir.config_parameter'].sudo().get_float(
           'discount_limit.max_discount_limit'
        )
        if limit <=0:
            return super().action_confirm()

        today = fields.Date.today()
        start_date = today.replace(day=1)
        end_date = start_date + relativedelta(months=1)
        print(type(start_date))


        orders = self.search([
                ('state','in',['sale','done']),
                ('date_order','>=',start_date),
                ('date_order','<',end_date),
            ])
        print (type(self.date_order))
        lines=orders.mapped('order_line') + self.order_line
        total_discount = sum(line.price_unit * line.product_uom_qty
                             * (line.discount) / 100
                             for line in lines)
        print(total_discount)

        if total_discount > limit:
           return {
                    'type': 'ir.actions.client',
                    'tag':'display_notification',
                     'params':{
                         'title': 'Warning',
                         'message': 'The monthly discount limit has been exceeded.',
                         'type': 'warning',
                         'sticky': False,
                         }
                 }
        return super().action_confirm()

