from odoo import models, fields, api


class AddThreadToPhoneWizard(models.TransientModel):
    _name = 'add.thread.to.phone.wizard'
    _description = 'Add Thread to Phone Wizard'

    phone_id = fields.Many2one('sgt.phone', string='Phone', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    thread_ids = fields.Many2many('sgt.thread', 'wizard_thread_phone_rel', 'wizard_id', 'thread_id',
                                  string='Select Thread Accounts',
                                  help='Thread can be on multiple phones')

    def action_add_thread(self):
        """Add selected Thread accounts to Phone or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing Thread accounts to Phone
            if self.thread_ids:
                # Add Phone to each Thread account
                for thread in self.thread_ids:
                    thread.write({'link_phone_ids': [(4, self.phone_id.id)]})
                return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new Thread account
            return {
                'name': 'Create Thread Account',
                'type': 'ir.actions.act_window',
                'res_model': 'sgt.thread',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_link_phone_ids': [(6, 0, [self.phone_id.id])]}
            }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}