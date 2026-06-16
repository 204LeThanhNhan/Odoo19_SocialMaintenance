from odoo import models, fields, api


class AddLibreWolfProfileToServerWizard(models.TransientModel):
    _name = 'add.librewolf.profile.to.server.wizard'
    _description = 'Add LibreWolf Profile to Server PC'

    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', required=True, readonly=True)
    create_new = fields.Boolean(string='Create New Profile', default=True)
    
    # For creating new profile (ID is auto-generated)
    name = fields.Char(string='Profile Name')
    note = fields.Text(string='Note')
    
    # For linking existing profile
    existing_profile_id = fields.Many2one('sgt.librewolf.profile', string='Existing Profile',
                                          domain=[('server_pc_id', '=', False), ('hub_vm_id', '=', False)])

    @api.onchange('create_new')
    def _onchange_create_new(self):
        """Clear fields when switching mode"""
        if self.create_new:
            self.existing_profile_id = False
        else:
            self.name = False
            self.note = False

    def action_add_profile(self):
        """Add or create LibreWolf profile for Server PC"""
        if self.create_new:
            # Create new profile (ID auto-generated)
            self.env['sgt.librewolf.profile'].create({
                'name': self.name,
                'note': self.note,
                'server_pc_id': self.server_pc_id.id
            })
        else:
            # Link existing profile
            if self.existing_profile_id:
                self.existing_profile_id.write({'server_pc_id': self.server_pc_id.id})
        
        return {'type': 'ir.actions.act_window_close'}