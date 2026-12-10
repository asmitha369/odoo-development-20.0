from odoo import models, fields, api,Command



class MachineTransfers(models.Model):
    _name = 'machine.transfers'
    _description = 'machine transfers'
    _rec_name = 'machine_id'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    machine_id = fields.Many2one('machine.management',
                                 string='Machine',)
    company_id = fields.Many2one('res.company',string="Company")
    active = fields.Boolean(string='Is Active', default=True)

    product_id = fields.Many2one('product.product',
                                 string='Product')

    orderline1_ids = fields.One2many('transfer.order.line',
                                    'transfer_id')



    available_machine_ids = fields.Many2many(
        'machine.management',
        compute='_compute_available_machine',)

    serial_number = fields.Char(string='Serial Number')

    transfer_date = fields.Datetime(string='Transfer Date', tracking=True,
                                    default=fields.Date.today)

    transfer_type = fields.Selection([
        ('install', 'Install'),
        ('remove', 'Remove'),
    ],traking=True,required=True)

    customer_id = fields.Many2one('res.partner', string='Customer',
                                  )

    internal_notes = fields.Text(string='Internal Notes', tracking=True, )

    is_transferred = fields.Boolean(string='Is Transferred', default=False)

    is_removed = fields.Boolean(string='Is Removed', default=False)

    transfer_state = (fields.Selection([('new', 'New'),
                                     ('transferred', 'Transferred'),
                                       ('removed', 'Removed'),],
                             default='new', string="State", tracking=True))

    @api.depends('transfer_type')
    def _compute_available_machine(self):
        """To filter machines based on transfer type"""
        Machine = self.env['machine.management']
        for record in self:
            if record.transfer_type == 'install':
                machines = Machine.search([
                    ('state', '=', 'active')
                ])
            elif record.transfer_type == 'remove':
                machines = Machine.search([
                    ('state', '=', 'inservice')
                ])
            else:
                machines = Machine.search([])
            record.write({
                'available_machine_ids': [
                    fields.Command.clear()]
            })
        record.write({
            'available_machine_ids':
                [fields.Command.link(id) for id in machines.ids]
        })


    @api.onchange('machine_id')
    def onchange_machine_id(self):
        """To add serial number based on machine id"""
        if self.machine_id:
            self.write({
                'serial_number': self.machine_id.serial_number
            })
        else:
            self.write({
                'serial_number': ''
            })


    def transfer_button(self):
        """To automatically change the state of the
         machine and to add customer based on transfer type"""
        for record in self:
            if record.transfer_type == 'install':
                record.machine_id.write({
                    'state': 'inservice',
                    'customer_id': record.customer_id.id,
                })
                record.write({
                    'transfer_state': 'transferred',
                    'is_removed': False,
                    'is_transferred': True,
                })
            else:
                record.machine_id.write({
                    'state':'active',
                    'customer_id': False,
                })
                record.write({
                    'transfer_state': 'removed',
                    'is_transferred': False,
                    'is_removed': True,
                })


    # def newbutton(self):
    #     self.write({
    #         'orderline1_ids':[
    #             Command.create({
    #                 'product1_id': 3,
    #                 'customer1_id': 3,
    #             })
    #         ]
    #     })



    # def newbutton(self):
    #     self.write({
    #         'orderline1_ids':[
    #             Command.update(6,{
    #                 'product1_id': 3,
    #                 'customer1_id': 1,
    #             })
    #         ]
    #     })



    # def newbutton(self):
    #     self.write({
    #         'orderline1_ids':[
    #             Command.delete(6)
    #         ]
    #     })

    # def newbutton(self):
    #     self.write({
    #         'orderline1_ids': [
    #             Command.unlink(5)
    #         ]
    #     })

    # def newbutton(self):
    #     self.write({
    #         'orderline1_ids': [
    #             Command.clear()
    #         ]
    #     })


    # def newbutton(self):
    #     self.write({
    #         'orderline1_ids': [
    #             Command.set([5]),
    #         ]
    #     })
