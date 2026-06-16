from odoo import models, fields, api


class AddFanpageToHubWizard(models.TransientModel):
    _name = 'add.fanpage.to.hub.wizard'
    _description = 'Add Fanpage to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    fanpage_ids = fields.Many2many('sgt.fanpage', 'wizard_fanpage_hub_rel', 'wizard_id', 'fanpage_id',
                                   string='Select Fanpage Accounts',
                                   help='Fanpage can be on multiple HUBs')

    def action_add_fanpage(self):
        """Add selected Fanpage accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Fanpage accounts to HUB
            if self.fanpage_ids:
                # Add HUB to each Fanpage account
                for fanpage in self.fanpage_ids:
                    fanpage.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Fanpage account
            return {
                'name': 'Create Fanpage',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.fanpage',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}