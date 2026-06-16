from odoo import models, fields, api


class AddYoutubeToHubWizard(models.TransientModel):
    _name = 'add.youtube.to.hub.wizard'
    _description = 'Add Youtube to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    youtube_ids = fields.Many2many('sgt.youtube', 'wizard_youtube_hub_rel', 'wizard_id', 'youtube_id',
                                   string='Select Youtube Accounts',
                                   help='Youtube can be on multiple HUBs')

    def action_add_youtube(self):
        """Add selected Youtube accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Youtube accounts to HUB
            if self.youtube_ids:
                # Add HUB to each Youtube account
                for youtube in self.youtube_ids:
                    youtube.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Youtube account
            return {
                'name': 'Create Youtube Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.youtube',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}