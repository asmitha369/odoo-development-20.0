from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"


    machine_ids = fields.One2many('machine.management',
                                  'customer_id')

    res_state=fields.Selection([('level 1','Level 1'),
                                ('level 2','Level 2'),],default='level 1')



    def action_archive(self):
        for record in self:
            record.machine_ids.with_context(skip_validation=True).action_archive()
        return super(ResPartner,self).action_archive()


