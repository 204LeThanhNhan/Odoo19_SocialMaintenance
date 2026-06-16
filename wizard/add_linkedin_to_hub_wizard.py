from odoo import models, fields, api


class AddLinkedInToHubWizard(models.TransientModel):
    _name = 'add.linkedin.to.hub.wizard'
    _description = 'Add LinkedIn to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    linkedin_ids = fields.Many2many('sgt.linkedin', 'wizard_linkedin_hub_rel', 'wizard_id', 'linkedin_id',
                                    string='Select LinkedIn Accounts',
                                    help='LinkedIn can be on multiple HUBs')

    def action_add_linkedin(self):
        """Add selected LinkedIn accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing LinkedIn accounts to HUB
            if self.linkedin_ids:
                # Add HUB to each LinkedIn account
                for linkedin in self.linkedin_ids:
                    linkedin.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new LinkedIn account
            return {
                'name': 'Create LinkedIn Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.linkedin',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}