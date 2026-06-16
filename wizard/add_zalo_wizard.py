from odoo import models, fields, api


class AddZaloWizard(models.TransientModel):
    _name = 'add.zalo.wizard'
    _description = 'Add Zalo Account to Phone Number'

    sdt_id = fields.Many2one('sgt.sdt', string='Phone Number', required=True, readonly=True)
    
    # Zalo fields
    zalo_name = fields.Char(string='Zalo Name', required=True)
    zalo_pass = fields.Char(string='Zalo Password')
    pass_backup = fields.Char(string='Backup Password')
    status = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], string='Status', default='active')
    contact = fields.Char(string='Contact')
    note = fields.Text(string='Note')
    
    # Relationships
    link_gmail_id = fields.Many2one('sgt.gmail', string='Link Gmail')
    link_hr = fields.Many2one('hr.employee', string='Assigned To')
    on_project = fields.Char(string='On Project')
    on_part = fields.Char(string='On Part')
    on_department = fields.Char(string='On Department')

    def action_create_zalo(self):
        """Create Zalo account for the phone number"""
        self.ensure_one()
        
        # Check if phone number already has Zalo account
        existing_zalo = self.env['sgt.zalo'].search([('sdt_id', '=', self.sdt_id.id)])
        if existing_zalo:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Warning',
                    'message': f'Phone number {self.sdt_id.phone_number} already has a Zalo account!',
                    'type': 'warning',
                }
            }
        
        # Create Zalo account
        self.env['sgt.zalo'].create({
            'sdt_id': self.sdt_id.id,
            'zalo_name': self.zalo_name,
            'zalo_pass': self.zalo_pass,
            'pass_backup': self.pass_backup,
            'status': self.status,
            'contact': self.contact,
            'note': self.note,
            'link_gmail_id': self.link_gmail_id.id if self.link_gmail_id else False,
            'link_hr': self.link_hr.id if self.link_hr else False,
            'on_project': self.on_project,
            'on_part': self.on_part,
            'on_department': self.on_department,
        })
        
        return {'type': 'ir.actions.act_window_close'}