from odoo import models, fields, api


class AddDiskWizard(models.TransientModel):
    _name = 'add.disk.wizard'
    _description = 'Add Disk to Server PC'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    disk_ids = fields.Many2many('sgt.disk', string='Select Disks', 
                                 domain="[('server_pc_id', '=', False)]",
                                 help='Only unassigned disks are shown')

    def action_add_disks(self):
        """Add selected disks to the server PC"""
        if self.disk_ids:
            self.disk_ids.write({'server_pc_id': self.server_pc_id.id})
        return {'type': 'ir.actions.act_window_close'}
