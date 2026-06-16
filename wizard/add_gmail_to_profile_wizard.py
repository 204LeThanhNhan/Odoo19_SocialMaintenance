from odoo import models, fields, api


class AddGmailToProfileWizard(models.TransientModel):
    _name = 'add.gmail.to.profile.wizard'
    _description = 'Add Gmail to LibreWolf Profile Wizard'

    profile_id = fields.Many2one('sgt.librewolf.profile', string='Profile', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    gmail_ids = fields.Many2many('sgt.gmail', 'wizard_gmail_profile_rel', 'wizard_id', 'gmail_id',
                                 string='Select Gmail Accounts',
                                 help='Gmail can be on multiple profiles')

    def action_add_gmail(self):
        """Add selected Gmail accounts to profile or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Gmail accounts to profile
            if self.gmail_ids:
                # Add profile to each Gmail account
                for gmail in self.gmail_ids:
                    gmail.write({'link_profile_ids': [(4, self.profile_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Gmail account
            return {
                'name': 'Create Gmail Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.gmail',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_profile_ids': [(6, 0, [self.profile_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}

