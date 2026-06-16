from odoo import models, fields, api


class AddTwitterToPhoneWizard(models.TransientModel):
    _name = 'add.twitter.to.phone.wizard'
    _description = 'Add Twitter to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    twitter_ids = fields.Many2many('sgt.twitter', 'wizard_twitter_phone_rel', 'wizard_id', 'twitter_id',
                                   string='Select Twitter Accounts',
                                   help='Twitter can be on multiple phones')

    def action_add_twitter(self):
        """Add selected Twitter accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Twitter accounts to Phone
            if self.twitter_ids:
                # Add Phone to each Twitter account
                for twitter in self.twitter_ids:
                    twitter.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Twitter account
            return {
                'name': 'Create Twitter Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.twitter',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}