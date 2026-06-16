from odoo import models, fields, api


class AddGroupFBToServerWizard(models.TransientModel):
    _name = 'add.group.fb.to.server.wizard'
    _description = 'Add Group FB to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    group_fb_ids = fields.Many2many('sgt.group.fb', 'wizard_group_fb_server_rel', 'wizard_id', 'group_fb_id',
                                    string='Select Group FB Accounts',
                                    help='Group FB can be on multiple Server PCs')

    def action_add_group_fb(self):
        """Add selected Group FB accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Group FB accounts to Server PC
            if self.group_fb_ids:
                # Add Server PC to each Group FB account
                for group_fb in self.group_fb_ids:
                    group_fb.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Group FB account
            return {
                'name': 'Create Group FB',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.group.fb',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}