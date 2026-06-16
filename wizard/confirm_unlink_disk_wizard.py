from odoo import models, fields, api


class ConfirmUnlinkDiskWizard(models.TransientModel):
    _name = 'confirm.unlink.disk.wizard'
    _description = 'Confirm Unlink Disk Wizard'

    message = fields.Html(string='Message', readonly=True)
    disk_ids = fields.Char(string='Disk IDs', readonly=True)

    def action_confirm_unlink(self):
        """Confirm and proceed with unlinking"""
        if self.disk_ids:
            disk_ids = [int(x) for x in self.disk_ids.split(',')]
            disks = self.env['sgt.disk'].browse(disk_ids)
            
            # Perform the unlink operation
            for disk in disks:
                old_server = disk.server_pc_id
                disk.write({'server_pc_id': False})
                
                # Log the unlink activity
                try:
                    self.env['sgt.activity.log'].log_activity(
                        action_type='unlink_relation',
                        model_name='sgt.disk',
                        record_id=disk.id,
                        record_name=disk.disk_title,
                        description=f"Unlinked from Server PC: {old_server.server_title if old_server else 'N/A'}",
                        relation_model='sgt.server.pc',
                        relation_record_id=old_server.id if old_server else 0,
                        relation_record_name=old_server.server_title if old_server else 'N/A'
                    )
                except:
                    pass
        
        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self):
        """Cancel unlinking"""
        return {'type': 'ir.actions.act_window_close'}