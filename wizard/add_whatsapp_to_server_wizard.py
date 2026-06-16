from odoo import models, fields, api


class AddWhatsAppToServerWizard(models.TransientModel):
    _name = 'add.whatsapp.to.server.wizard'
    _description = 'Add WhatsApp to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'wizard_whatsapp_server_rel', 'wizard_id', 'whatsapp_id',
                                    string='Select WhatsApp Accounts',
                                    help='WhatsApp can be on multiple Server PCs')

    def action_add_whatsapp(self):
        """Add selected WhatsApp accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing WhatsApp accounts to Server PC
            if self.whatsapp_ids:
                # Add Server PC to each WhatsApp account
                for whatsapp in self.whatsapp_ids:
                    whatsapp.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new WhatsApp account
            return {
                'name': 'Create WhatsApp Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.whatsapp',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}