from odoo import models, fields, api


class AddInstagramToPhoneWizard(models.TransientModel):
    _name = 'add.instagram.to.phone.wizard'
    _description = 'Add Instagram to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    instagram_ids = fields.Many2many('sgt.instagram', 'wizard_instagram_phone_rel', 'wizard_id', 'instagram_id',
                                     string='Select Instagram Accounts',
                                     help='Instagram can be on multiple phones')

    def action_add_instagram(self):
        """Add selected Instagram accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Instagram accounts to Phone
            if self.instagram_ids:
                # Add Phone to each Instagram account
                for instagram in self.instagram_ids:
                    instagram.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Instagram account
            return {
                'name': 'Create Instagram Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.instagram',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}