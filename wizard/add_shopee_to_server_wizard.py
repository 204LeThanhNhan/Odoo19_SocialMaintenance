from odoo import models, fields, api


class AddShopeeToServerWizard(models.TransientModel):
    _name = 'add.shopee.to.server.wizard'
    _description = 'Add Shopee to Server PC Wizard'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    shopee_ids = fields.Many2many('sgt.shopee', 'wizard_shopee_server_rel', 'wizard_id', 'shopee_id',
                                  string='Select Shopee Accounts',
                                  help='Shopee can be on multiple Server PCs')

    def action_add_shopee(self):
        """Add selected Shopee accounts to Server PC or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Shopee accounts to Server PC
            if self.shopee_ids:
                # Add Server PC to each Shopee account
                for shopee in self.shopee_ids:
                    shopee.write({'link_server_pc_ids': [(4, self.server_pc_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Shopee account
            return {
                'name': 'Create Shopee Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.shopee',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_server_pc_ids': [(6, 0, [self.server_pc_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}