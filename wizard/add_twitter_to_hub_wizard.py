from odoo import models, fields, api


class AddTwitterToHubWizard(models.TransientModel):
    _name = 'add.twitter.to.hub.wizard'
    _description = 'Add Twitter to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    twitter_ids = fields.Many2many('sgt.twitter', 'wizard_twitter_hub_rel', 'wizard_id', 'twitter_id',
                                   string='Select Twitter Accounts',
                                   help='Twitter can be on multiple HUBs')

    def action_add_twitter(self):
        """Add selected Twitter accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Twitter accounts to HUB
            if self.twitter_ids:
                # Add HUB to each Twitter account
                for twitter in self.twitter_ids:
                    twitter.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Twitter account
            return {
                'name': 'Create Twitter Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.twitter',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}