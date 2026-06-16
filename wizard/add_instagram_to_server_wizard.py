from odoo import models, fields, api


class AddInstagramToServerWizard(models.TransientModel):
    _name = 'add.instagram.to.server.wizard'
    _description = 'Add Instagram to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    instagram_ids = fields.Many2many('sgt.instagram', 'wizard_instagram_server_rel', 'wizard_id', 'instagram_id',
                                     string='Select Instagram Accounts',
                                     help='Instagram can be on multiple Server PCs')

    def action_add_instagram(self):
        """Add selected Instagram accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Instagram accounts to Server PC
            if self.instagram_ids:
                # Add Server PC to each Instagram account
                for instagram in self.instagram_ids:
                    instagram.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Instagram account
            return {
                'name': 'Create Instagram Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.instagram',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}