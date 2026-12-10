from dateutil.relativedelta import relativedelta
from odoo import models, fields, api
from odoo.exceptions import ValidationError, AccessError
from odoo.exceptions import UserError


class MachineManagement(models.Model):
    _name = 'machine.management'
    _description = 'Machines'

    _inherit = ['mail.thread', 'mail.activity.mixin']

    _unique_serial_no = models.Constraint(
        'unique(serial_no)',
        'The serial number must be unique',
    )

    name = fields.Char(string="Name",
                       tracking=True,
                       help="Machine Name", required=True)

    company_id=fields.Many2one('res.company',string="Company",)

    date_of_purchase = fields.Date(string="Date of purchase",
                                   tracking=True,
                                   help="Date of purchase",
                                   default=fields.Date.today())
    purchase_value = fields.Monetary(currency_field="currency_id",
                                     string="Purchase Value",
                                     tracking=True,
                                     help="Purchase Value")
    currency_id = fields.Many2one('res.currency',
                                  default=lambda
                                      self: self.env.company.currency_id)
    customer_id = fields.Many2one('res.partner', string="Customer",
                                  tracking=True, help="Customer", readonly=True)
    state = fields.Selection([('active', 'Active'),
                              ('inservice', 'Inservice')],
                             default='active', string="State", tracking=True)
    image = fields.Image(string='Image')

    machine_description = fields.Char(string="Description", tracking=True,
                                      default="Please enter:")

    is_warranty = fields.Boolean(string="Warranty", tracking=True,
                                 help="Warranty")
    machine_instructions = fields.Html(string="Machine Instructions")

    serial_number = fields.Char(string="Serial No", tracking=True)

    company_id = fields.Many2one('res.company', string='Company',
                                 default=lambda self: self.env.company)

    sequence_number = fields.Char(
        string="Sequence Number", copy=False,
        default=lambda self: ('New'), tracking=True, readonly=True)

    machine_ids = fields.One2many('machine.transfers',
                                  'machine_id')

    machine_type_id = fields.Many2one('machine.types', required=True)

    machine_tag_ids = fields.Many2many('machine.tag')

    orderline_ids = fields.One2many('machine.order.line',
                                    'machine_id')

    transfer_ids = fields.One2many('machine.transfers',
                                   'machine_id',
                                   string="Transfer History")

    transfer_count = fields.Integer(compute='_compute_transfer_count')

    service_ids= fields.One2many('machine.service',
                                'machine_id')

    machine_age = fields.Integer(compute='_compute_machine_age')

    service_frequency = fields.Selection(
       [
           ('monthly', 'Monthly'),
           ('weekly', 'Weekly'),
           ('yearly', 'Yearly'),
       ],required=True)

    last_service_date=fields.Date(string="Last Service Date",
                                  compute='_compute_last_service_date',
                                  store=True)
    active = fields.Boolean(default=True)


    def action_archive(self):
        """When archiving machines the transfers associated with the machine
         also archives and it checks whether the machine has
          any open case existing"""
        for record in self:
          if not self.env.user.has_group('machine_management.group_machine_manager'):
              raise AccessError("only managers can archive or delete machines")
          if not self.env.context.get('skip_validation'):
            if record.state != 'active':
                raise UserError("You can only archive machines that "
                                "are in active state")

            open_case=record.service_ids.filtered(
                lambda s: s.service_state in ['open', 'started']
            )[:1]
            if open_case:
                return{
                    'type':'ir.actions.client',
                    'tag':'display_notification',
                    'params': {
                        'title':'Warning',
                        'message':'This machine has an open service case,'
                                  'Please close the case',
                        'type':'warning',
                        'sticky':False,
                    }
                }
            record.transfer_ids.write({
                'active':False,
            })
        return super(MachineManagement, self).action_archive()



    @api.depends('service_ids.date','service_ids.service_state')
    def _compute_last_service_date(self):
        """Compute last service date of machine"""
        for record in self:
            services = (record.service_ids.filtered(
               lambda s:s.service_state == 'done')
                    ).sorted(
                key=lambda s: s.date,reverse=True)
            record.write({
                'last_service_date': services[0].date if services else False
                         })





    @api.depends('transfer_ids')
    def _compute_transfer_count(self):
        """To get the transfer count"""
        for record in self:
            record.transfer_count = len(record.transfer_ids)


    @api.model_create_multi
    def create(self, vals_list):
        """ To generate sequence numbers"""
        for vals in vals_list:
            if vals.get('sequence_number', ('New')) == ('New'):
                vals['sequence_number'] = (self.env['ir.sequence'].next_by_code
                                           ('machine.management'))
        return super(MachineManagement, self).create(vals_list)


    @api.constrains('purchase_value')
    def _check_purchase_value(self):
        """validation for purchase value"""
        for record in self:
            if record.purchase_value <= 0:
                raise (ValidationError
                       ("The purchase value must be greater than zero."))


    def transfer_history_button(self):
        """To generate machine transfer history"""
        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Machine Transfer History',
            'res_model': 'machine.transfers',
            'view_mode': 'list,form',
            'domain': [('machine_id', '=', self.id)],
            'context': {
                'default_machine_id': self.id

            }
    }


    def machine_transfer_button(self):
        """To redirect to machine transfer form from machines form"""
        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': ' New Machine Transfer',
            'res_model': 'machine.transfers',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_machine_id': self.id
            }
        }


    def service_case_button(self):
        """To create new service case from machines form"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Machine Service Case',
            'res_model': 'machine.service',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_machine_id': self.id,
                'default_customer_id': self.customer_id.id
            }
        }

    def service_history_button(self):
        """To generate machine service history ,we will be able to see
        all services related to specific machine"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Machine Service History',
            'res_model': 'machine.service',
            'view_mode': 'list,form',
            'domain': [('machine_id', '=', self.id)],
            'context': {
                'default_machine_id': self.id
            }
        }


    @api.depends('date_of_purchase')
    def _compute_machine_age(self):
        """To get the machine age"""
        today = fields.Date.today()
        for record in self:
               if record.date_of_purchase:
                   record.machine_age = relativedelta(today,
                                                record.date_of_purchase).years
               else:
                   record.machine_age=0


    # @api.ondelete(at_uninstall=False)
    # def _check_before_delete(self):
    #     for record in self:
    #         if record.state == 'inservice':
    #             raise UserError(
    #                 "You can't delete machines that "
    #                 "have any transfers associated with it."
    #             )


    @api.ondelete(at_uninstall=False)
    def _check_before_delete(self):
        """To prevent the deletion of machine that have any transfers
        associated with it"""
        for record in self:
            if record.transfer_count > 0:
                raise UserError("You can't delete machines that "
                                "have any transfers associated with it.")


    @api.model
    def cron_create_machine_service(self):
        """To create new service case from machines form"""
        print("inside")
        today = fields.Date.today()

        machines=self.search([
               ('state', '=', 'inservice')
           ])
        # print(machines)

        for machine in machines:
            service = machine.service_ids.filtered(
                lambda s: s.service_state in ['open', 'started']
            )
            if service:
                continue

            if not machine.last_service_date:
                self.env['machine.service'].create({
                    'machine_id': machine.id,
                    'service_state': 'open',
                    'date': today,
                    'customer_id': machine.customer_id.id,
                })
                continue

            if machine.service_frequency == 'weekly':
                print(machine.service_frequency)
                next_service=machine.last_service_date + relativedelta(weeks=1)

            elif machine.service_frequency == 'monthly':
                print(machine.service_frequency)
                next_service=machine.last_service_date + relativedelta(months=1)

            elif machine.service_frequency == 'yearly':
                print(machine.service_frequency)
                next_service=machine.last_service_date + relativedelta(years=1)
            else:
                continue

            print(next_service)
            if next_service <= today:
                if not service:
                    self.env['machine.service'].create({
                        'machine_id': machine.id,
                        'service_state': 'open',
                        'date': next_service,
                        'customer_id':machine.customer_id.id,
                    })


























    # def www_button(self):
#     for rec in self:
#         machines_model = self.env['machine.management']
#         count = machines_model.search_count([
#             ('state', '=', 'active')
#         ])
#         print(count)


# def new_button(self):
#     for record in self:
#         machines = self.env['machine.management'].create({
#             'name':'machine101',
#             'state':'active',
#             'serial_number': '101',
#     })

# def www_button(self):
#     for record in self:
#         machine = self.env['machine.management'].browse(record.id)
#
#         machine.write({
#             'orderline_ids': [
#                 Command.create({
#                     'product_id': 3,
#                     'quantity': 2,
#                 })
#             ]
#         })

# def www_button(self):
#     for record in self:
#      machine = self.env['machine.management'].browse(record.id)
#     self.write({
#         'orderline_ids': [
#             Command.link(4)
#         ]
#     })

# def www_button(self):
#     for record in self:
#      machine = self.env['machine.management'].browse(record.id)
#     self.write({
#         'orderline_ids': [
#             Command.unlink(3)
#         ]
#     })


# def www_button(self):
#     for record in self:
#      machine = self.env['machine.management'].browse(record.id)
#     self.write({
#         'orderline_ids': [
#             Command.update(2,{
#                 'quantity':5,
#             })
#         ]
#     })


# def www_button(self):
#    for record in self:
#     record.write({
#         'orderline_ids': [
#             Command.delete(7),
#         ]
#     })
