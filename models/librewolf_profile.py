from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LibreWolfProfile(models.Model):
    _name = 'sgt.librewolf.profile'
    _description = 'LibreWolf Browser Profile'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'id desc'
    _rec_name = 'profile_title'

    # ID tự tăng (sử dụng id mặc định của Odoo)
    name = fields.Char(string='Profile Name', required=True)
    profile_title = fields.Char(string='Profile Title', compute='_compute_profile_title', store=True)
    hub_vm_id = fields.Many2one('sgt.hub.vm', string='On HUB VM', ondelete='set null')
    server_pc_id = fields.Many2one('sgt.server.pc', string='On Server PC', ondelete='set null')
    location = fields.Char(string='Location', compute='_compute_location', store=True,
                           help='Shows full hierarchy from Profile to Server PC')
    note = fields.Text(string='Note')
    
    # Gmail Relationship
    gmail_ids = fields.Many2many('sgt.gmail', 'gmail_profile_rel', 'profile_id', 'gmail_id',
                                 string='Gmail Accounts')
    
    # Social Media Relationships
    facebook_ids = fields.Many2many('sgt.facebook', 'facebook_profile_rel', 'profile_id', 'facebook_id',
                                    string='Facebook Accounts')
    instagram_ids = fields.Many2many('sgt.instagram', 'instagram_profile_rel', 'profile_id', 'instagram_id',
                                     string='Instagram Accounts')
    thread_ids = fields.Many2many('sgt.thread', 'thread_profile_rel', 'profile_id', 'thread_id',
                                  string='Thread Accounts')
    linkedin_ids = fields.Many2many('sgt.linkedin', 'linkedin_profile_rel', 'profile_id', 'linkedin_id',
                                    string='LinkedIn Accounts')
    tiktok_ids = fields.Many2many('sgt.tiktok', 'tiktok_profile_rel', 'profile_id', 'tiktok_id',
                                  string='TikTok Accounts')
    twitter_ids = fields.Many2many('sgt.twitter', 'twitter_profile_rel', 'profile_id', 'twitter_id',
                                   string='Twitter Accounts')
    youtube_ids = fields.Many2many('sgt.youtube', 'youtube_profile_rel', 'profile_id', 'youtube_id',
                                   string='Youtube Accounts')
    shopee_ids = fields.Many2many('sgt.shopee', 'shopee_profile_rel', 'profile_id', 'shopee_id',
                                  string='Shopee Accounts')
    viber_ids = fields.Many2many('sgt.viber', 'viber_profile_rel', 'profile_id', 'viber_id',
                                 string='Viber Accounts')
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'whatsapp_profile_rel', 'profile_id', 'whatsapp_id',
                                    string='WhatsApp Accounts')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.constrains('hub_vm_id', 'server_pc_id')
    def _check_single_location(self):
        """Ensure profile is only in one location at a time"""
        for record in self:
            if record.hub_vm_id and record.server_pc_id:
                raise ValidationError(
                    'LibreWolf Profile chỉ có thể ở 1 nơi duy nhất!\n'
                    'Vui lòng chọn On HUB VM hoặc On Server PC, không thể chọn cả hai.'
                )

    @api.onchange('hub_vm_id')
    def _onchange_hub_vm_id(self):
        """Clear Server PC when HUB VM is selected and auto-save"""
        if self.hub_vm_id:
            self.server_pc_id = False
            # Auto-save the change
            if self.id:
                self._auto_save_location_change()

    @api.onchange('server_pc_id')
    def _onchange_server_pc_id(self):
        """Clear HUB VM when Server PC is selected and auto-save"""
        if self.server_pc_id:
            self.hub_vm_id = False
            # Auto-save the change
            if self.id:
                self._auto_save_location_change()

    def _auto_save_location_change(self):
        """Auto-save location changes and refresh parent view"""
        try:
            # Save the current record
            self.env.cr.commit()
            # Return action to refresh parent view
            return {
                'type': 'ir.actions.client',
                'tag': 'reload_parent'
            }
        except Exception:
            # If commit fails, rollback
            self.env.cr.rollback()
            pass

    @api.depends('name')
    def _compute_profile_title(self):
        for record in self:
            parts = []
            if record.id:
                parts.append(str(record.id))
            if record.name:
                parts.append(record.name)
            record.profile_title = ' - '.join(parts) if parts else record.name or ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this LibreWolf Profile"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.librewolf.profile'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends('profile_title', 'hub_vm_id', 'hub_vm_id.hub_title', 'hub_vm_id.disk_id', 
                 'hub_vm_id.disk_id.disk_title', 'hub_vm_id.disk_id.server_pc_id', 
                 'hub_vm_id.disk_id.server_pc_id.server_title',
                 'server_pc_id', 'server_pc_id.server_title')
    def _compute_location(self):
        for record in self:
            parts = []
            if record.profile_title:
                parts.append(record.profile_title)
            
            # Chỉ có thể có 1 trong 2: HUB VM hoặc Server PC
            if record.hub_vm_id:
                # Profile → HUB → Disk → Server PC
                if record.hub_vm_id.hub_title:
                    parts.append(record.hub_vm_id.hub_title)
                if record.hub_vm_id.disk_id and record.hub_vm_id.disk_id.disk_title:
                    parts.append(record.hub_vm_id.disk_id.disk_title)
                if record.hub_vm_id.disk_id and record.hub_vm_id.disk_id.server_pc_id and record.hub_vm_id.disk_id.server_pc_id.server_title:
                    parts.append(record.hub_vm_id.disk_id.server_pc_id.server_title)
            elif record.server_pc_id:
                # Profile → Server PC
                if record.server_pc_id.server_title:
                    parts.append(record.server_pc_id.server_title)
            
            record.location = ' -> '.join(parts) if parts else ''

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(LibreWolfProfile, self).create(vals_list)
        # Recompute profile_title after creation to include ID
        records._compute_profile_title()
        
        # Define Many2many relationship fields to track
        m2m_fields = {
            'gmail_ids': ('sgt.gmail', 'gmail_title'),
            'facebook_ids': ('sgt.facebook', 'fb_title'),
            'instagram_ids': ('sgt.instagram', 'instagram_title'),
            'thread_ids': ('sgt.thread', 'thread_title'),
            'linkedin_ids': ('sgt.linkedin', 'linkedin_title'),
            'tiktok_ids': ('sgt.tiktok', 'tiktok_title'),
            'twitter_ids': ('sgt.twitter', 'twitter_title'),
            'youtube_ids': ('sgt.youtube', 'youtube_title'),
            'shopee_ids': ('sgt.shopee', 'shopee_title'),
            'viber_ids': ('sgt.viber', 'viber_title'),
            'whatsapp_ids': ('sgt.whatsapp', 'whatsapp_title'),
        }
        
        # Log creation
        for record, vals in zip(records, vals_list):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='create',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.profile_title,
                    description=f"Created LibreWolf Profile: {record.profile_title}",
                    new_values=vals
                )
            except:
                pass
            
            # Log initial Many2many relationships created during creation
            for field_name, (model_name, title_field) in m2m_fields.items():
                if field_name in vals:
                    linked_ids = getattr(record, field_name).ids
                    for linked_id in linked_ids:
                        try:
                            related_record = self.env[model_name].browse(linked_id)
                            if related_record.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='link',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.profile_title,
                                    description=f"Linked to {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field, '')}",
                                    relation_model=model_name,
                                    relation_record_id=linked_id,
                                    relation_record_name=getattr(related_record, title_field, '')
                                )
                        except:
                            pass
        
        return records

    def write(self, vals):
        """Override write to log record updates and relationship changes"""
        # Store old hub_vm_id and server_pc_id before update
        old_hub_vm_ids = {record.id: record.hub_vm_id.id if record.hub_vm_id else False for record in self}
        old_server_pc_ids = {record.id: record.server_pc_id.id if record.server_pc_id else False for record in self}
        
        # Store old values for logging
        old_values_list = []
        old_relationships = []
        
        # Define Many2many relationship fields to track
        m2m_fields = {
            'gmail_ids': ('sgt.gmail', 'gmail_title'),
            'facebook_ids': ('sgt.facebook', 'fb_title'),
            'instagram_ids': ('sgt.instagram', 'instagram_title'),
            'thread_ids': ('sgt.thread', 'thread_title'),
            'linkedin_ids': ('sgt.linkedin', 'linkedin_title'),
            'tiktok_ids': ('sgt.tiktok', 'tiktok_title'),
            'twitter_ids': ('sgt.twitter', 'twitter_title'),
            'youtube_ids': ('sgt.youtube', 'youtube_title'),
            'shopee_ids': ('sgt.shopee', 'shopee_title'),
            'viber_ids': ('sgt.viber', 'viber_title'),
            'whatsapp_ids': ('sgt.whatsapp', 'whatsapp_title'),
        }
        
        for record in self:
            old_values = {}
            for field in vals.keys():
                if hasattr(record, field):
                    old_values[field] = getattr(record, field)
            old_values_list.append(old_values)
            
            # Store old Many2many relationships
            old_m2m = {}
            for field_name in m2m_fields.keys():
                if field_name in vals:
                    old_m2m[field_name] = getattr(record, field_name).ids
            old_relationships.append(old_m2m)
        
        result = super(LibreWolfProfile, self).write(vals)
        
        if 'name' in vals:
            # Recompute profile_title when name changes
            self._compute_profile_title()
        
        # Log the changes - only log when profile_title changes (which happens when name changes)
        # This ensures log is written immediately when user changes name and presses Enter
        # Also log when other important fields change
        should_log = 'profile_title' in vals or 'hub_vm_id' in vals or 'server_pc_id' in vals or any(
            field_name in vals for field_name in [
                'gmail_ids', 'facebook_ids', 'instagram_ids', 'thread_ids', 
                'linkedin_ids', 'tiktok_ids', 'twitter_ids', 'youtube_ids', 
                'shopee_ids', 'viber_ids', 'whatsapp_ids'
            ]
        )
        
        if should_log:
            for record, old_values, old_m2m in zip(self, old_values_list, old_relationships):
                # Log regular field updates (only if profile_title changed, which means name changed)
                if 'profile_title' in vals:
                    try:
                        self.env['sgt.activity.log'].log_activity(
                            action_type='write',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.profile_title,
                            description=f"Updated LibreWolf Profile: {record.profile_title}",
                            old_values=old_values,
                            new_values=vals
                        )
                    except:
                        pass
                
                # Log Many2one relationship changes (hub_vm_id)
                if 'hub_vm_id' in vals:
                    old_hub_vm_id = old_hub_vm_ids.get(record.id)
                    new_hub_vm_id = record.hub_vm_id.id if record.hub_vm_id else False
                    
                    if old_hub_vm_id != new_hub_vm_id:
                        # Log unlink from old HUB VM
                        if old_hub_vm_id:
                            try:
                                old_hub = self.env['sgt.hub.vm'].browse(old_hub_vm_id)
                                if old_hub.exists():
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='unlink_relation',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.profile_title,
                                        description=f"Unlinked from HUB VM: {old_hub.hub_title}",
                                        relation_model='sgt.hub.vm',
                                        relation_record_id=old_hub_vm_id,
                                        relation_record_name=old_hub.hub_title
                                    )
                            except:
                                pass
                        
                        # Log link to new HUB VM
                        if new_hub_vm_id:
                            try:
                                new_hub = self.env['sgt.hub.vm'].browse(new_hub_vm_id)
                                if new_hub.exists():
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='link',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.profile_title,
                                        description=f"Linked to HUB VM: {new_hub.hub_title}",
                                        relation_model='sgt.hub.vm',
                                        relation_record_id=new_hub_vm_id,
                                        relation_record_name=new_hub.hub_title
                                    )
                            except:
                                pass
                
                # Log Many2one relationship changes (server_pc_id)
                if 'server_pc_id' in vals:
                    old_server_pc_id = old_server_pc_ids.get(record.id)
                    new_server_pc_id = record.server_pc_id.id if record.server_pc_id else False
                    
                    if old_server_pc_id != new_server_pc_id:
                        # Log unlink from old Server PC
                        if old_server_pc_id:
                            try:
                                old_server = self.env['sgt.server.pc'].browse(old_server_pc_id)
                                if old_server.exists():
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='unlink_relation',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.profile_title,
                                        description=f"Unlinked from Server PC: {old_server.server_title or old_server.name}",
                                        relation_model='sgt.server.pc',
                                        relation_record_id=old_server_pc_id,
                                        relation_record_name=old_server.server_title or old_server.name
                                    )
                            except:
                                pass
                        
                        # Log link to new Server PC
                        if new_server_pc_id:
                            try:
                                new_server = self.env['sgt.server.pc'].browse(new_server_pc_id)
                                if new_server.exists():
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='link',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.profile_title,
                                        description=f"Linked to Server PC: {new_server.server_title or new_server.name}",
                                        relation_model='sgt.server.pc',
                                        relation_record_id=new_server_pc_id,
                                        relation_record_name=new_server.server_title or new_server.name
                                    )
                            except:
                                pass
                
                # Log Many2many relationship changes
                for field_name, (model_name, title_field) in m2m_fields.items():
                    if field_name in vals and field_name in old_m2m:
                        old_ids = set(old_m2m[field_name])
                        new_ids = set(getattr(record, field_name).ids)
                        
                        # Detect added relationships (link)
                        added_ids = new_ids - old_ids
                        for added_id in added_ids:
                            try:
                                related_record = self.env[model_name].browse(added_id)
                                if related_record.exists():
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='link',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.profile_title,
                                        description=f"Linked to {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field, '')}",
                                        relation_model=model_name,
                                        relation_record_id=added_id,
                                        relation_record_name=getattr(related_record, title_field, '')
                                    )
                            except:
                                pass
                        
                        # Detect removed relationships (unlink)
                        removed_ids = old_ids - new_ids
                        for removed_id in removed_ids:
                            try:
                                related_record = self.env[model_name].browse(removed_id)
                                if related_record.exists():
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='unlink_relation',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.profile_title,
                                        description=f"Unlinked from {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field, '')}",
                                        relation_model=model_name,
                                        relation_record_id=removed_id,
                                        relation_record_name=getattr(related_record, title_field, '')
                                    )
                            except:
                                pass
        
        # If hub_vm_id or server_pc_id changed, trigger refresh on old HUB VM
        if 'hub_vm_id' in vals or 'server_pc_id' in vals:
            for record in self:
                old_hub_vm_id = old_hub_vm_ids.get(record.id)
                if old_hub_vm_id and old_hub_vm_id != (record.hub_vm_id.id if record.hub_vm_id else False):
                    # Profile moved away from old HUB VM, trigger refresh
                    old_hub_vm = self.env['sgt.hub.vm'].browse(old_hub_vm_id)
                    if old_hub_vm.exists():
                        # Force recompute of One2many field
                        old_hub_vm.invalidate_recordset(['librewolf_profile_ids'])
        
        return result

    def unlink(self):
        records_info = []
        for record in self:
            records_info.append({
                'name': record.profile_title,
                'values': {'name': record.name, 'hub_vm_id': record.hub_vm_id.id if record.hub_vm_id else None}
            })
        
        result = super(LibreWolfProfile, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted LibreWolf Profile: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result

    # Action methods to open wizards for adding social media accounts
    def action_add_gmail(self):
        """Open wizard to link Gmail account"""
        return {
            'name': 'Add Gmail Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.gmail.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
            }
        }

    def action_add_facebook(self):
        """Open wizard to create/link Facebook account"""
        return {
            'name': 'Add Facebook Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'facebook'
            }
        }

    def action_add_instagram(self):
        """Open wizard to create/link Instagram account"""
        return {
            'name': 'Add Instagram Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'instagram'
            }
        }

    def action_add_thread(self):
        """Open wizard to create/link Thread account"""
        return {
            'name': 'Add Thread Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'thread'
            }
        }

    def action_add_linkedin(self):
        """Open wizard to create/link LinkedIn account"""
        return {
            'name': 'Add LinkedIn Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'linkedin'
            }
        }

    def action_add_tiktok(self):
        """Open wizard to create/link TikTok account"""
        return {
            'name': 'Add TikTok Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'tiktok'
            }
        }

    def action_add_twitter(self):
        """Open wizard to create/link Twitter account"""
        return {
            'name': 'Add Twitter/X Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'twitter'
            }
        }

    def action_add_youtube(self):
        """Open wizard to create/link Youtube account"""
        return {
            'name': 'Add Youtube Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'youtube'
            }
        }

    def action_add_shopee(self):
        """Open wizard to create/link Shopee account"""
        return {
            'name': 'Add Shopee Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'shopee'
            }
        }

    def action_add_viber(self):
        """Open wizard to create/link Viber account"""
        return {
            'name': 'Add Viber Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'viber'
            }
        }

    def action_add_whatsapp(self):
        """Open wizard to create/link WhatsApp account"""
        return {
            'name': 'Add WhatsApp Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.to.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_profile_id': self.id,
                'default_social_type': 'whatsapp'
            }
        }

    def action_unlink_profile(self):
        """Unlink profile from HUB VM without deleting the profile"""
        self.write({'hub_vm_id': False})
        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def action_save_and_close(self):
        """Save changes and close form"""
        # Changes are already saved by Odoo's ORM
        return {
            'type': 'ir.actions.client',
            'tag': 'history_back'
        }
    
    def action_unlink_profile_from_server(self):
        """Unlink profile from Server PC with confirmation (called from Server PC view)"""
        profile_id = self.env.context.get('profile_id')
        if profile_id:
            profile = self.env['sgt.librewolf.profile'].browse(profile_id)
            if profile.exists():
                server_name = profile.server_pc_id.server_title if profile.server_pc_id else ""
                return {
                    'name': 'Xác nhận gỡ liên kết',
                    'type': 'ir.actions.act_window',
                    'res_model': 'confirm.unlink.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_message': f'Bạn có chắc chắn muốn gỡ liên kết LibreWolf Profile "{profile.profile_title}" khỏi Server PC "{server_name}"?',
                        'default_model_name': profile._name,
                        'default_record_id': profile.id,
                        'default_action_method': '_perform_unlink_from_server'
                    }
                }
        return {'type': 'ir.actions.client', 'tag': 'reload'}
    
    def _perform_unlink_from_server(self):
        """Actual unlink from server operation without confirmation"""
        self.write({'server_pc_id': False})
        return {'type': 'ir.actions.client', 'tag': 'reload'}
    
    def action_unlink_profile_from_hub(self):
        """Unlink profile from HUB VM with confirmation (called from HUB VM view)"""
        profile_id = self.env.context.get('profile_id')
        if profile_id:
            profile = self.env['sgt.librewolf.profile'].browse(profile_id)
            if profile.exists():
                hub_name = profile.hub_vm_id.hub_title if profile.hub_vm_id else ""
                return {
                    'name': 'Xác nhận gỡ liên kết',
                    'type': 'ir.actions.act_window',
                    'res_model': 'confirm.unlink.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_message': f'Bạn có chắc chắn muốn gỡ liên kết LibreWolf Profile "{profile.profile_title}" khỏi HUB VM "{hub_name}"?',
                        'default_model_name': profile._name,
                        'default_record_id': profile.id,
                        'default_action_method': '_perform_unlink_from_hub'
                    }
                }
        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def _perform_unlink_from_hub(self):
        """Actual unlink from hub operation without confirmation"""
        self.write({'hub_vm_id': False})
        return {'type': 'ir.actions.client', 'tag': 'reload'}
