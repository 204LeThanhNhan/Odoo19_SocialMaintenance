from odoo import models, fields, api


class AddFanpageToServerWizard(models.TransientModel):
    _name = 'add.fanpage.to.server.wizard'
    _description = 'Add Fanpage to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    fanpage_ids = fields.Many2many('sgt.fanpage', 'wizard_fanpage_server_rel', 'wizard_id', 'fanpage_id',
                                   string='Select Fanpage Accounts',
                                   help='Fanpage can be on multiple Server PCs')

    def action_add_fanpage(self):
        """Add selected Fanpage accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Fanpage accounts to Server PC
            if self.fanpage_ids:
                # Add Server PC to each Fanpage account
                for fanpage in self.fanpage_ids:
                    fanpage.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Fanpage account
            return {
                'name': 'Create Fanpage',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.fanpage',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}