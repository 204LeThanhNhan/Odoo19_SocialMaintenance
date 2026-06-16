from odoo import models, fields, api


class AddThreadToHubWizard(models.TransientModel):
    _name = 'add.thread.to.hub.wizard'
    _description = 'Add Thread to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    thread_ids = fields.Many2many('sgt.thread', 'wizard_thread_hub_rel', 'wizard_id', 'thread_id',
                                  string='Select Thread Accounts',
                                  help='Thread can be on multiple HUBs')

    def action_add_thread(self):
        """Add selected Thread accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Thread accounts to HUB
            if self.thread_ids:
                # Add HUB to each Thread account
                for thread in self.thread_ids:
                    thread.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Thread account
            return {
                'name': 'Create Thread Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.thread',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}