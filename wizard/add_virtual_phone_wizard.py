from odoo import models, fields, api


class AddVirtualPhoneWizard(models.TransientModel):
    _name = 'add.virtual.phone.wizard'
    _description = 'Add Virtual Phone to Disk'

    disk_id = fields.Many2one('sgt.disk', string='Disk', required=True)
    phone_ids = fields.Many2many('sgt.phone', string='Select Virtual Phones', 
                                  domain="[('is_virtual', '=', True), ('disk_id', '=', False)]",
                                  help='Only unassigned virtual phones are shown')
    
    # Fields for creating new phone
    create_new = fields.Boolean(string='Create New Virtual Phone', default=False)
    phone_id = fields.Char(string='ID Phone')
    model_imei = fields.Char(string='Model + IMEI')
    icloud_user = fields.Char(string='iCloud User')
    icloud_pass = fields.Char(string='iCloud Pass')
    on_part = fields.Char(string='On Part')
    on_department = fields.Char(string='On Department')

    def action_add_phones(self):
        """Add selected virtual phones to the disk or create new one"""
        if self.create_new:
            # Create new virtual phone and assign to disk
            self.env['sgt.phone'].create({
                'phone_id': self.phone_id,
                'model_imei': self.model_imei,
                'icloud_user': self.icloud_user,
                'icloud_pass': self.icloud_pass,
                'on_part': self.on_part,
                'on_department': self.on_department,
                'is_virtual': True,
                'disk_id': self.disk_id.id
            })
        elif self.phone_ids:
            # Add existing phones to disk
            self.phone_ids.write({'disk_id': self.disk_id.id})
        return {'type': 'ir.actions.act_window_close'}
