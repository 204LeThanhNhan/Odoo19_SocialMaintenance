from odoo import models, fields, api


class AddLibreWolfProfileWizard(models.TransientModel):
    _name = 'add.librewolf.profile.wizard'
    _description = 'Add LibreWolf Profile to HUB VM'

    hub_vm_id = fields.Many2one('sgt.hub.vm', string='HUB VM', required=True, readonly=True)
    create_new = fields.Boolean(string='Create New Profile', default=True)
    
    # For creating new profile (ID is auto-generated)
    name = fields.Char(string='Profile Name')
    note = fields.Text(string='Note')
    
    # For linking existing profile
    existing_profile_id = fields.Many2one('sgt.librewolf.profile', string='Existing Profile',
                                          domain=[('hub_vm_id', '=', False)])

    @api.onchange('create_new')
    def _onchange_create_new(self):
        """Clear fields when switching mode"""
        if self.create_new:
            self.existing_profile_id = False
        else:
            self.name = False
            self.note = False

    def action_add_profile(self):
        """Add or create LibreWolf profile for HUB VM"""
        if self.create_new:
            # Create new profile (ID auto-generated)
            self.env['sgt.librewolf.profile'].create({
                'name': self.name,
                'note': self.note,
                'hub_vm_id': self.hub_vm_id.id
            })
        else:
            # Link existing profile
            if self.existing_profile_id:
                self.existing_profile_id.write({'hub_vm_id': self.hub_vm_id.id})
        
        return {'type': 'ir.actions.act_window_close'}

