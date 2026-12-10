from odoo import api, fields,models
from  odoo.exceptions import UserError
from odoo.exceptions import ValidationError





class EmployeeTransfer(models.Model):
    _name = 'employee.transfer'
    _rec_name = 'employee_id'



    employee_id = fields.Many2one('hr.employee',string="Employee name")

    current_company_id=fields.Many2one('res.company',
                                  string="Current Company",copy=False)
    destination_company_id = fields.Many2one('res.company'
                                   ,string="Destination Company",required=True,
                                             )
    transfer_date = fields.Datetime(string="Transfer Date",
                                    default= fields.Datetime.now())
    transfer_reason=fields.Text(string="Transfer Reason",copy=False)
    manager_id=fields.Many2one('res.users',string="Approver",
                              required=True)
    transfer_state=fields.Selection(selection=[
        ('new','New'),
        ('submitted','Submitted'),
        ('approved','Approved'),
        ('refused','Refused'),
    ],default='new',copy=False)
    sequence_number = fields.Char(
        string="Sequence Number", copy=False,
        default=lambda self: ('New'),readonly=True)

    pending_amount=fields.Float(string="Pending Amount Employee Owes",copy=False)
    balance_amount=fields.Float(string="Balance Amount Company Owes",copy=False)

    is_transferred = fields.Boolean(string='Is Transferred', default=False)

    is_refused= fields.Boolean(string='Is Refused', default=False)

    is_employee_paid =fields.Boolean(string='Is Paid',copy=False,default=False,
                            compute='_compute_is_employee_paid')
    is_company_paid = fields.Boolean(string='Is Company Paid',copy=False,
                                     compute='_compute_is_company_paid',
                                     default=False,)
    @api.depends('balance_amount')
    def _compute_is_company_paid(self):
        """To compute is_company_paid field to hide the button"""
        for record in self:
            payments=self.env['account.payment'].search([
                ('employee_transfer_id', '=', record.id),
                ('state', '=', 'paid'),
                ('payment_type', '=', 'outbound'),
            ])
            print(payments,"oubound payment")
            total_paid=sum(payments.mapped('amount'))
            if total_paid >= record.balance_amount:
                self.write({
                    'is_company_paid':True
                })
            else:
                self.write({
                    'is_company_paid':False
                })


    @api.depends('pending_amount')
    def _compute_is_employee_paid(self):
        """To compute is_employee_paid field to hide the button"""
        for record in self:
            payments=self.env['account.payment'].search([
                ('employee_transfer_id', '=', record.id),
                ('state', '=', 'paid'),
                ('payment_type', '=', 'inbound'),
            ])
            print(payments,"wwwwww")
            total_paid=sum(payments.mapped('amount'))
            if total_paid >= record.pending_amount:
                self.write({
                    'is_employee_paid':True
                })
            else:
                self.write({
                    'is_employee_paid':False
                })

    @api.constrains('current_company_id','destination_company_id')
    def _check_company_(self):
        """To check whether the current company and destination company are same"""
        for record in self:
            if record.current_company_id == record.destination_company_id:
                raise ValidationError("destination company must be "
                                      "different from current company")


    @api.model_create_multi
    def create(self, vals_list):
        """ To generate sequence numbers"""
        for vals in vals_list:
            if vals.get('sequence_number', ('New')) == ('New'):
                 vals['sequence_number'] = (self.env['ir.sequence'].next_by_code
                                           ('employee.transfer'))
        return super(EmployeeTransfer, self).create(vals_list)



    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        """To get the employees current company"""
        if self.employee_id:
         self.write({'current_company_id':self.employee_id.company_id})


    def submit_request_button(self):
        """button to submit an employee transfer request"""
        self.ensure_one()
        self.write({'transfer_state': 'submitted'})

    def approve_request_button(self):
        """button to approve an employee transfer request"""
        self.ensure_one()
        payments = self.env['account.payment'].search([
                ('employee_transfer_id', '=', self.id),
                ('partner_id', '=',self.employee_id.work_contact_id.id),
                ('state', '=', 'paid'),
            ])
        employee_paid = sum(payments.filtered(
                lambda p: p.payment_type == 'inbound'
            ).mapped('amount')
        )
        company_paid=sum(payments.filtered(
                lambda p: p.payment_type == 'outbound'
            ).mapped('amount')
        )
        print(employee_paid,"employeeee")
        print(company_paid,"companyyyyyy")
        if employee_paid < self.pending_amount:
            raise UserError("Employee have some pending amount existing,"
                            "Please receive it first")

        if company_paid < self.balance_amount:
            raise UserError("Company payment is still pending")
        self.employee_id.write({
            'company_id': self.destination_company_id.id,
        })
        self.write({
            'transfer_state': 'approved',
            'is_transferred': True,
        })





    def refuse_request_button(self):
        """button to refuse an employee transfer request"""
        self.ensure_one()
        self.write({
            'transfer_state': 'refused',
            'is_refused': True,
                    })


    def create_payment_button(self):
        """Button to create an employee payment"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': ' New payment',
            'res_model': 'account.payment',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_amount': self.pending_amount,
                'default_partner_id': self.employee_id.work_contact_id.id,
                'default_employee_transfer_id': self.id,
            }
        }


    def make_payment_button(self):
        """Button to make an company payment"""
        self.ensure_one()
        if self.balance_amount <= 0:
            raise ValidationError("No pending company amount")
        return {
            'type': 'ir.actions.act_window',
            'name': ' Employee payment',
            'res_model': 'account.payment',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_amount': self.balance_amount,
                'default_partner_id': self.employee_id.work_contact_id.id,
                'default_employee_transfer_id': self.id,
                'default_payment_type': 'outbound',
            }
        }


    def payment_history_button(self):
        """To generate machine transfer history"""
        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'payment History',
            'res_model': 'account.payment',
            'view_mode': 'list,form',
            'domain': [('employee_transfer_id', '=', self.id)],
    }