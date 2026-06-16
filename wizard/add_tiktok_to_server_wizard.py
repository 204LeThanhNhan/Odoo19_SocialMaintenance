from odoo import models, fields, api


class AddTikTokToServerWizard(models.TransientModel):
    _name = 'add.tiktok.to.server.wizard'
    _description = 'Add TikTok to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    tiktok_ids = fields.Many2many('sgt.tiktok', 'wizard_tiktok_server_rel', 'wizard_id', 'tiktok_id',
                                  string='Select TikTok Accounts',
                                  help='TikTok can be on multiple Server PCs')

    def action_add_tiktok(self):
        """Add selected TikTok accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing TikTok accounts to Server PC
            if self.tiktok_ids:
                # Add Server PC to each TikTok account
                for tiktok in self.tiktok_ids:
                    tiktok.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new TikTok account
            return {
                'name': 'Create TikTok Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.tiktok',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}