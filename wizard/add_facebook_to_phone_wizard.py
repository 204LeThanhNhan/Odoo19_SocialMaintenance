from odoo import models, fields, api


class AddFacebookToPhoneWizard(models.TransientModel):
    _name = 'add.facebook.to.phone.wizard'
    _description = 'Add Facebook to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    facebook_ids = fields.Many2many('sgt.facebook', 'wizard_facebook_phone_rel', 'wizard_id', 'facebook_id',
                                    string='Select Facebook Accounts',
                                    help='Facebook can be on multiple phones')

    def action_add_facebook(self):
        """Add selected Facebook accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Facebook accounts to Phone
            if self.facebook_ids:
                # Add Phone to each Facebook account
                for facebook in self.facebook_ids:
                    facebook.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Facebook account
            return {
                'name': 'Create Facebook Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.facebook',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}