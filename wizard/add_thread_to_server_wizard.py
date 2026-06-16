from odoo import models, fields, api


class AddThreadToServerWizard(models.TransientModel):
    _name = 'add.thread.to.server.wizard'
    _description = 'Add Thread to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    thread_ids = fields.Many2many('sgt.thread', 'wizard_thread_server_rel', 'wizard_id', 'thread_id',
                                  string='Select Thread Accounts',
                                  help='Thread can be on multiple Server PCs')

    def action_add_thread(self):
        """Add selected Thread accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Thread accounts to Server PC
            if self.thread_ids:
                # Add Server PC to each Thread account
                for thread in self.thread_ids:
                    thread.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Thread account
            return {
                'name': 'Create Thread Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.thread',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}