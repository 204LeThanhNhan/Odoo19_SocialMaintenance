from odoo import models, fields, api


class AddYoutubeToPhoneWizard(models.TransientModel):
    _name = 'add.youtube.to.phone.wizard'
    _description = 'Add Youtube to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    youtube_ids = fields.Many2many('sgt.youtube', 'wizard_youtube_phone_rel', 'wizard_id', 'youtube_id',
                                   string='Select Youtube Accounts',
                                   help='Youtube can be on multiple phones')

    def action_add_youtube(self):
        """Add selected Youtube accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Youtube accounts to Phone
            if self.youtube_ids:
                # Add Phone to each Youtube account
                for youtube in self.youtube_ids:
                    youtube.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Youtube account
            return {
                'name': 'Create Youtube Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.youtube',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}