from odoo import models, fields, api


class TransferProfileWizard(models.TransientModel):
    _name = 'transfer.profile.wizard'
    _description = 'Transfer LibreWolf Profile Wizard'

    profile_id = fields.Many2one('sgt.librewolf.profile', string='Profile', required=True, readonly=True)
    current_server_pc_id = fields.Many2one('sgt.server.pc', string='Current Server PC', readonly=True)
    current_hub_vm_id = fields.Many2one('sgt.hub.vm', string='Current HUB VM', readonly=True)
    
    transfer_type = fields.Selection([
        ('server', 'Transfer to Server PC'),
        ('hub', 'Transfer to HUB VM')
    ], string='Transfer To', required=True, default='server')
    
    target_server_pc_id = fields.Many2one('sgt.server.pc', string='Target Server PC',
                                          domain="[('id', '!=', current_server_pc_id)]")
    target_hub_vm_id = fields.Many2one('sgt.hub.vm', string='Target HUB VM',
                                       domain="[('id', '!=', current_hub_vm_id)]")

    @api.onchange('transfer_type')
    def _onchange_transfer_type(self):
        """Clear target fields when transfer type changes"""
        if self.transfer_type == 'server':
            self.target_hub_vm_id = False
        else:
            self.target_server_pc_id = False

    def action_transfer_profile(self):
        """Transfer profile and all its social accounts to target machine"""
        self.ensure_one()
        
        if not self.profile_id:
            return
            
        profile = self.profile_id
        old_location = profile.location or profile.profile_title
        
        # Determine target machine
        if self.transfer_type == 'server' and self.target_server_pc_id:
            # Transfer to Server PC
            profile.write({
                'server_pc_id': self.target_server_pc_id.id,
                'hub_vm_id': False
            })
            target_name = self.target_server_pc_id.server_title
            
        elif self.transfer_type == 'hub' and self.target_hub_vm_id:
            # Transfer to HUB VM
            profile.write({
                'hub_vm_id': self.target_hub_vm_id.id,
                'server_pc_id': False
            })
            target_name = self.target_hub_vm_id.hub_title
        else:
            return
        
        # Refresh location after transfer
        profile._compute_location()
        new_location = profile.location or profile.profile_title
        
        # Log the main transfer
        try:
            self.env['sgt.activity.log'].log_activity(
                action_type='transfer',
                model_name=profile._name,
                record_id=profile.id,
                record_name=profile.profile_title,
                source_location=old_location,
                target_location=new_location,
                description=f"Profile transferred via wizard from {old_location} to {new_location}"
            )
        except:
            pass
        
        # Transfer all social accounts linked to this profile
        social_models = [
            'sgt.facebook', 'sgt.instagram', 'sgt.thread', 'sgt.linkedin',
            'sgt.tiktok', 'sgt.twitter', 'sgt.youtube', 'sgt.shopee',
            'sgt.viber', 'sgt.whatsapp'
        ]
        
        transferred_accounts = []
        
        for model_name in social_models:
            if model_name in self.env:
                # Find all social accounts linked to this profile
                social_accounts = self.env[model_name].search([
                    ('link_profile_ids', 'in', [profile.id])
                ])
                
                for account in social_accounts:
                    if self.transfer_type == 'server' and self.target_server_pc_id:
                        # Add to target server PC and remove from current location
                        if self.current_server_pc_id:
                            account.write({
                                'link_server_pc_ids': [(4, self.target_server_pc_id.id), (3, self.current_server_pc_id.id)]
                            })
                        elif self.current_hub_vm_id:
                            account.write({
                                'link_server_pc_ids': [(4, self.target_server_pc_id.id)],
                                'link_hub_ids': [(3, self.current_hub_vm_id.id)]
                            })
                    elif self.transfer_type == 'hub' and self.target_hub_vm_id:
                        # Add to target HUB VM and remove from current location
                        if self.current_server_pc_id:
                            account.write({
                                'link_hub_ids': [(4, self.target_hub_vm_id.id)],
                                'link_server_pc_ids': [(3, self.current_server_pc_id.id)]
                            })
                        elif self.current_hub_vm_id:
                            account.write({
                                'link_hub_ids': [(4, self.target_hub_vm_id.id), (3, self.current_hub_vm_id.id)]
                            })
                    
                    # Log individual account transfer
                    try:
                        self.env['sgt.activity.log'].log_activity(
                            action_type='transfer',
                            model_name=account._name,
                            record_id=account.id,
                            record_name=account.display_name,
                            source_location=old_location,
                            target_location=new_location,
                            description=f"Transferred with profile {profile.profile_title} via wizard"
                        )
                    except:
                        pass
                    
                    transferred_accounts.append(account.display_name)
        
        # Create summary log
        summary_info = {
            'profile': profile.profile_title,
            'transferred_accounts': transferred_accounts,
            'transfer_type': self.transfer_type,
            'user': self.env.user.name
        }
        
        try:
            self.env['sgt.activity.log'].log_activity(
                action_type='transfer',
                model_name='transfer.profile.wizard',
                record_id=self.id,
                record_name=f"Transfer Wizard - {profile.profile_title}",
                description=f"Bulk transfer completed: {len(transferred_accounts)} social accounts transferred with profile",
                source_location=old_location,
                target_location=new_location,
                context_info=summary_info
            )
        except:
            pass
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Transfer Completed',
                'message': f'Profile "{profile.profile_title}" and {len(transferred_accounts)} social accounts transferred to {target_name}',
                'type': 'success',
                'sticky': False,
            }
        }