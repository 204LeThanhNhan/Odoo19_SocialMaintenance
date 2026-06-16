from odoo import models, fields, api


class AddSDTWizard(models.TransientModel):
    _name = 'add.sdt.wizard'
    _description = 'Add Phone Number to Phone'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    sdt_ids = fields.Many2many('sgt.sdt', string='Select Phone Numbers', 
                                domain="[('phone_id', '=', False)]",
                                help='Only unassigned phone numbers are shown')

    def action_add_sdts(self):
        """Add selected phone numbers to the phone"""
        if self.sdt_ids:
            self.sdt_ids.write({'phone_id': self.phone_id.id})
        return {'type': 'ir.actions.act_window_close'}
