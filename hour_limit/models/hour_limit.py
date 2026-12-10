from odoo import api, fields, models,Command
from odoo.exceptions import UserError


class HourLimit(models.Model):
    _inherit = 'project.task'
    hours_per_day = fields.Float(string="Hours per Day")

    @api.constrains('timesheet_ids','hours_per_day')
    def _check_hours_per_day(self):
         """To check the time spent of the employee exceed the hours per day"""
         for record in self:
              # eight_timesheet = record.timesheet_ids.filtered(lambda t:t.unit_amount == 8)
              team_lead = record.timesheet_ids.filtered(lambda e:e.employee_id.is_team_lead == True)
         print(team_lead)
         if not team_lead:
              for line in record.timesheet_ids:
                      partner_id=line.employee_id
                      date=line.date
                      timesheets= record.timesheet_ids.filtered(
                          lambda t: t.employee_id == partner_id and t.date == date)
                      total_timespent=sum(timesheets.mapped('unit_amount'))
                      if total_timespent > record.hours_per_day:
                            raise UserError("Total Time spent can't exceed  Hours per day")




class Employee(models.Model):
    _inherit = 'hr.employee'


    is_team_lead=fields.Boolean(string="Team Lead")





