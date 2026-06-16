from odoo import models, fields, api


class AddFanpageToPhoneWizard(models.TransientModel):
    _name = 'add.fanpage.to.phone.wizard'
    _description = 'Add Fanpage to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    fanpage_ids = fields.Many2many('sgt.fanpage', 'wizard_fanpage_phone_rel', 'wizard_id', 'fanpage_id',
                                   string='Select Fanpage Accounts',
                                   help='Fanpage can be on multiple phones')

    def action_add_fanpage(self):
        """Add selected Fanpage accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Fanpage accounts to Phone
            if self.fanpage_ids:
                # Add Phone to each Fanpage account
                for fanpage in self.fanpage_ids:
                    fanpage.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Fanpage account
            return {
                'name': 'Create Fanpage',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.fanpage',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}