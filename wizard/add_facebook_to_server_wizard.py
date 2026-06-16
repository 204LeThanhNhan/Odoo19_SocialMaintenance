from odoo import models, fields, api


class AddFacebookToServerWizard(models.TransientModel):
    _name = 'add.facebook.to.server.wizard'
    _description = 'Add Facebook to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    facebook_ids = fields.Many2many('sgt.facebook', 'wizard_facebook_server_rel', 'wizard_id', 'facebook_id',
                                    string='Select Facebook Accounts',
                                    help='Facebook can be on multiple Server PCs')

    def action_add_facebook(self):
        """Add selected Facebook accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Facebook accounts to Server PC
            if self.facebook_ids:
                # Add Server PC to each Facebook account
                for facebook in self.facebook_ids:
                    facebook.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Facebook account
            return {
                'name': 'Create Facebook Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.facebook',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}