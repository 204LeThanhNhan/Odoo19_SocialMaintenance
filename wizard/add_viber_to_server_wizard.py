from odoo import models, fields, api


class AddViberToServerWizard(models.TransientModel):
    _name = 'add.viber.to.server.wizard'
    _description = 'Add Viber to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    viber_ids = fields.Many2many('sgt.viber', 'wizard_viber_server_rel', 'wizard_id', 'viber_id',
                                 string='Select Viber Accounts',
                                 help='Viber can be on multiple Server PCs')

    def action_add_viber(self):
        """Add selected Viber accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Viber accounts to Server PC
            if self.viber_ids:
                # Add Server PC to each Viber account
                for viber in self.viber_ids:
                    viber.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Viber account
            return {
                'name': 'Create Viber Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.viber',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}