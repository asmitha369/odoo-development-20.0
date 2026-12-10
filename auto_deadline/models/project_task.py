from odoo import api, fields, models, tools
from odoo.exceptions import ValidationError


class ProjectTask(models.Model):
    _inherit = "project.task"

    estimated_hours = fields.Float(string="Estimated Hours",
                                   store=True)
    auto_deadline = fields.Datetime(string="Auto Deadline",
                                    compute='_compute_auto_deadline', store=True
                                    )

    @api.constrains('user_ids')
    def _check_assignee(self):
        for record in self:
            if len(record.user_ids) > 1:
                raise ValidationError("Only one assignee per task is allowed")

    @api.depends('create_date', 'user_ids', 'estimated_hours')
    def _compute_auto_deadline(self):
        for record in self:
            if record.create_date and record.estimated_hours > 0 and record.user_ids:
             assignee = self.env['hr.employee'].search([
                ('user_id', '=', record.user_ids.id)
            ])
             if assignee and assignee.resource_calendar_id:

                calendar = assignee.resource_calendar_id
                print(calendar)
                
                record.auto_deadline = calendar.plan_hours(
                record.estimated_hours,
                record.create_date,
            )
