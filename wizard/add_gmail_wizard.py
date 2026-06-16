from odoo import models, fields, api


class AddGmailWizard(models.TransientModel):
    _name = 'add.gmail.wizard'
    _description = 'Add Gmail to Phone or HUB VM'

    phone_id = fields.Many2one('sgt.phone', string='Phone')
    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM')
    target_display = fields.Char(string='Adding Gmail to', compute='_compute_target_display')
    gmail_ids = fields.Many2many('sgt.gmail', string='Select Gmail Accounts',
                                  help='Select gmail accounts to add')

    @api.depends('phone_id', 'hub_vm_id')
    def _compute_target_display(self):
        for record in self:
            if record.phone_id:
                record.target_display = f"Phone: {record.phone_id.phone_title or record.phone_id.name}"
            elif record.hub_vm_id:
                record.target_display = f"HUB VM: {record.hub_vm_id.hub_title or record.hub_vm_id.name}"
            else:
                record.target_display = ''

    def action_add_gmails(self):
        """Add selected gmail accounts to the phone or HUB VM"""
        if self.gmail_ids:
            if self.phone_id:
                # Add phone to each gmail's link_phone_ids
                for gmail in self.gmail_ids:
                    gmail.write({'link_phone_ids': [(4, self.phone_id.id)]})
            elif self.hub_vm_id:
                # Add hub to each gmail's link_hub_ids
                for gmail in self.gmail_ids:
                    gmail.write({'link_hub_ids': [(4, self.hub_vm_id.id)]})
        return {'type': 'ir.actions.act_window_close'}
