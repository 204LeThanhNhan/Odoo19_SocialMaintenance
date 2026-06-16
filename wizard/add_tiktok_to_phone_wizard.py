from odoo import models, fields, api


class AddTikTokToPhoneWizard(models.TransientModel):
    _name = 'add.tiktok.to.phone.wizard'
    _description = 'Add TikTok to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    tiktok_ids = fields.Many2many('sgt.tiktok', 'wizard_tiktok_phone_rel', 'wizard_id', 'tiktok_id',
                                  string='Select TikTok Accounts',
                                  help='TikTok can be on multiple phones')

    def action_add_tiktok(self):
        """Add selected TikTok accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing TikTok accounts to Phone
            if self.tiktok_ids:
                # Add Phone to each TikTok account
                for tiktok in self.tiktok_ids:
                    tiktok.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new TikTok account
            return {
                'name': 'Create TikTok Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.tiktok',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}