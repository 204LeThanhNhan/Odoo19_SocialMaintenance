from odoo import models, fields, api


class AddYoutubeToServerWizard(models.TransientModel):
    _name = 'add.youtube.to.server.wizard'
    _description = 'Add Youtube to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    youtube_ids = fields.Many2many('sgt.youtube', 'wizard_youtube_server_rel', 'wizard_id', 'youtube_id',
                                   string='Select Youtube Accounts',
                                   help='Youtube can be on multiple Server PCs')

    def action_add_youtube(self):
        """Add selected Youtube accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Youtube accounts to Server PC
            if self.youtube_ids:
                # Add Server PC to each Youtube account
                for youtube in self.youtube_ids:
                    youtube.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Youtube account
            return {
                'name': 'Create Youtube Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.youtube',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}