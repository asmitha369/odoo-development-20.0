
from odoo import fields, models,api
from odoo import Command
from odoo.orm.decorators import depends


class MachineService(models.Model):
    _name = "machine.service"
    _description = "Machine Service"
    _rec_name = "machine_id"
    _inherit = ['mail.thread', 'mail.activity.mixin']



    machine_id = fields.Many2one('machine.management',
                               string="Machine",)
    customer_id = fields.Many2one('res.partner',string="Customer")
    date = fields.Date(string="Date",  default=fields.Date.today())
    service_description = fields.Char(string="Description")
    internal_notes = fields.Html(string="Internal Notes")
    tech_person_ids = fields.Many2many('res.users',string="Tech Person"
                                   ,required=True)
    service_state =fields.Selection([
        ('open','Open'),
        ('started','Started'),
        ('done','Done'),
        ('cancelled','Cancelled'),
    ], default='open')
    company_id = fields.Many2one('res.company',string="Company",
                        default=lambda self: self.env.user.company_id)
    service_orderline_ids = fields.One2many('machine.order.line',
                                                              'service_id')
    invoice_id = fields.Many2one('account.move')
    invoice_count = fields.Integer(compute='_compute_invoice_count')

    available_product_ids = fields.Many2many(
        'product.product',
        compute='_compute_available_products' )

    service_ribbon = fields.Selection([
        ('draft', 'Draft'),
        ('paid', 'Paid'),
    ],compute='_compute_service_ribbon',store=True)

    @api.depends('customer_id.res_state',
                 'invoice_id.payment_state',
                 'invoice_id.state',)
    def _compute_service_ribbon(self):
        for record in self:
             if record.customer_id.res_state == 'level 2':
                 if record.invoice_id.state == 'draft':
                     record.write({
                         'service_ribbon':'draft'
                     })
                 elif record.invoice_id.payment_state == 'paid':
                     record.write({
                         'service_ribbon':'paid'
                     })
                 else:
                     record.write({'service_ribbon':False })
             else:
                 record.write({'service_ribbon': False })




    @api.depends('invoice_id')
    def _compute_invoice_count(self):
        """To get the number of invoices"""
        for record in self:
            record.invoice_count = len(record.invoice_id)


    @api.depends('machine_id')
    def _compute_available_products(self):
        """To filter products based on machines"""
        product = self.env['product.product']
        for record in self:
            if record.machine_id:
                products = record.machine_id.orderline_ids.mapped('product_id')
            else:
                products =product.search([])
        record.available_product_ids = [fields.Command.set(products.ids)]



    @api.onchange('machine_id')
    def _onchange_machine_id(self):
        """To get the same orderlines of machines"""
        orderlines = [Command.clear()]
        for line in self.machine_id.orderline_ids:

            orderlines.append(Command.create({
                   'product_id': line.product_id.id,
                   'quantity': line.quantity,
                   'unit_id': line.unit_id.id
            }))

        self.write({'service_orderline_ids': orderlines})



    def start_service(self):
        """Button to start the service"""
        self.ensure_one()
        self.write({'service_state':'started'})


    def close_service(self):
        """Button to close the service"""
        self.ensure_one()
        for  record in self:
            self.write({'service_state': 'done'})


        mail_template = self.env.ref("machine_management.mail_template_to_customers")
        mail_template.send_mail(self.id, force_send=True)







    def create_invoice_button(self):
        """Button to create invoice"""
        self.ensure_one()

        invoice_lines=[]
        service_product = self.env.ref(
            'machine_management.product_service_charge')

        invoice = self.customer_id.invoice_ids.filtered(
            lambda r: r.move_type == 'out_invoice'
                      and r.state == 'draft'
        )[:1]
        if invoice:
            service_chargeline = invoice.invoice_line_ids.filtered(
                lambda line:line.product_id == service_product
            )
            if not service_chargeline:
                invoice_lines.append(Command.create({
                    'product_id': service_product.id,
                }))
        else:
            invoice_lines.append(Command.create({
                'product_id': service_product.id,
            }))

        for line in self.service_orderline_ids:
            invoice_lines.append(Command.create({
                'product_id': line.product_id.id,
                'quantity': line.quantity,
                'product_uom_id': line.unit_id.id
            }))

        if invoice:
            invoice.write({'invoice_line_ids':invoice_lines})
        else:
            invoice = self.env['account.move'].create({
                'move_type':'out_invoice',
                'partner_id': self.customer_id.id,
                'invoice_date': fields.Date.today(),
            })
            invoice.write({'invoice_line_ids': invoice_lines})

        self.write({'invoice_id': invoice.id})
        return{
            'name':'customer invoice',
            'type':'ir.actions.act_window',
            'res_model':'account.move',
            'view_mode':'form',
            'res_id':invoice.id,
            'target':'current',
        }

    def invoice_smart_button(self):
        return {
            'name': 'customer invoice',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'res_id': self.invoice_id.id,
            'target': 'current',
            'domain': [('id', 'in', self.invoice_id.id)],
        }


















