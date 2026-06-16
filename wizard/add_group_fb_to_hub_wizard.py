from odoo import models, fields, api


class AddGroupFBToHubWizard(models.TransientModel):
    _name = 'add.group.fb.to.hub.wizard'
    _description = 'Add Group FB to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    group_fb_ids = fields.Many2many('sgt.group.fb', 'wizard_group_fb_hub_rel', 'wizard_id', 'group_fb_id',
                                    string='Select Group FB Accounts',
                                    help='Group FB can be on multiple HUBs')

    def action_add_group_fb(self):
        """Add selected Group FB accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Group FB accounts to HUB
            if self.group_fb_ids:
                # Add HUB to each Group FB account
                for group_fb in self.group_fb_ids:
                    group_fb.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Group FB account
            return {
                'name': 'Create Group FB',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.group.fb',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}