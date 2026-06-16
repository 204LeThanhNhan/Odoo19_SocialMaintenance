from odoo import models, fields, api


class AddWhatsAppToHubWizard(models.TransientModel):
    _name = 'add.whatsapp.to.hub.wizard'
    _description = 'Add WhatsApp to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'wizard_whatsapp_hub_rel', 'wizard_id', 'whatsapp_id',
                                    string='Select WhatsApp Accounts',
                                    help='WhatsApp can be on multiple HUBs')

    def action_add_whatsapp(self):
        """Add selected WhatsApp accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing WhatsApp accounts to HUB
            if self.whatsapp_ids:
                # Add HUB to each WhatsApp account
                for whatsapp in self.whatsapp_ids:
                    whatsapp.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new WhatsApp account
            return {
                'name': 'Create WhatsApp Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.whatsapp',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}