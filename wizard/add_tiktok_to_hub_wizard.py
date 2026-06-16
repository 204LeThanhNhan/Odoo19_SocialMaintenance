from odoo import models, fields, api


class AddTikTokToHubWizard(models.TransientModel):
    _name = 'add.tiktok.to.hub.wizard'
    _description = 'Add TikTok to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    tiktok_ids = fields.Many2many('sgt.tiktok', 'wizard_tiktok_hub_rel', 'wizard_id', 'tiktok_id',
                                  string='Select TikTok Accounts',
                                  help='TikTok can be on multiple HUBs')

    def action_add_tiktok(self):
        """Add selected TikTok accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing TikTok accounts to HUB
            if self.tiktok_ids:
                # Add HUB to each TikTok account
                for tiktok in self.tiktok_ids:
                    tiktok.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new TikTok account
            return {
                'name': 'Create TikTok Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.tiktok',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}