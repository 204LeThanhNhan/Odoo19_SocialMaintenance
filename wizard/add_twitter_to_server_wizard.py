from odoo import models, fields, api


class AddTwitterToServerWizard(models.TransientModel):
    _name = 'add.twitter.to.server.wizard'
    _description = 'Add Twitter to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    twitter_ids = fields.Many2many('sgt.twitter', 'wizard_twitter_server_rel', 'wizard_id', 'twitter_id',
                                   string='Select Twitter Accounts',
                                   help='Twitter can be on multiple Server PCs')

    def action_add_twitter(self):
        """Add selected Twitter accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Twitter accounts to Server PC
            if self.twitter_ids:
                # Add Server PC to each Twitter account
                for twitter in self.twitter_ids:
                    twitter.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Twitter account
            return {
                'name': 'Create Twitter Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.twitter',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}