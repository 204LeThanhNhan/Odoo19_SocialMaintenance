from odoo import models, fields, api


class AddShopeeToHubWizard(models.TransientModel):
    _name = 'add.shopee.to.hub.wizard'
    _description = 'Add Shopee to HUB VM Wizard'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    shopee_ids = fields.Many2many('sgt.shopee', 'wizard_shopee_hub_rel', 'wizard_id', 'shopee_id',
                                  string='Select Shopee Accounts',
                                  help='Shopee can be on multiple HUBs')

    def action_add_shopee(self):
        """Add selected Shopee accounts to HUB or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Shopee accounts to HUB
            if self.shopee_ids:
                # Add HUB to each Shopee account
                for shopee in self.shopee_ids:
                    shopee.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Shopee account
            return {
                'name': 'Create Shopee Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.shopee',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_hub_ids': [(6, 0, [self.hub_vm_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}