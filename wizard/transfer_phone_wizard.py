from odoo import models, fields, api


class TransferPhoneWizard(models.TransientModel):
    _name = 'transfer.phone.wizard'
    _description = 'Transfer Phone to Another Disk'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True, readonly=True)
    current_disk_id = fields.Many2one('sgt.disk', string='Current Disk', readonly=True)
    new_disk_id = fields.Many2one('sgt.disk', string='Transfer to Disk', required=True,
                                   help='Select the new disk for this phone')

    def action_transfer(self):
        """Transfer phone to new disk"""
        if self.phone_id and self.new_disk_id:
            self.phone_id.write({'disk_id': self.new_disk_id.id})
        return {'type': 'ir.actions.act_window_close'}
