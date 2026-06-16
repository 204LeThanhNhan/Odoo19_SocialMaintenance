from odoo import models, fields, api


class AddHubVMWizard(models.TransientModel):
    _name = 'add.hub.vm.wizard'
    _description = 'Add HUB VM to Disk'

    disk_id = fields.Many2one('sgt.disk', string='Disk', required=True)
    hub_vm_ids = fields.Many2many('sgt.hub.vm', string='Select HUB VMs', 
                                   domain="[('disk_id', '=', False)]",
                                   help='Only unassigned HUB VMs are shown')

    def action_add_hub_vms(self):
        """Add selected HUB VMs to the disk"""
        if self.hub_vm_ids:
            self.hub_vm_ids.write({'disk_id': self.disk_id.id})
        return {'type': 'ir.actions.act_window_close'}
