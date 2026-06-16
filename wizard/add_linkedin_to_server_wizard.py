from odoo import models, fields, api


class AddLinkedInToServerWizard(models.TransientModel):
    _name = 'add.linkedin.to.server.wizard'
    _description = 'Add LinkedIn to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    linkedin_ids = fields.Many2many('sgt.linkedin', 'wizard_linkedin_server_rel', 'wizard_id', 'linkedin_id',
                                    string='Select LinkedIn Accounts',
                                    help='LinkedIn can be on multiple Server PCs')

    def action_add_linkedin(self):
        """Add selected LinkedIn accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing LinkedIn accounts to Server PC
            if self.linkedin_ids:
                # Add Server PC to each LinkedIn account
                for linkedin in self.linkedin_ids:
                    linkedin.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new LinkedIn account
            return {
                'name': 'Create LinkedIn Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.linkedin',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}