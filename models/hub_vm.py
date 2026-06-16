from odoo import models, fields, api


class HubVM(models.Model):
    _name = 'sgt.hub.vm'
    _description = 'HUB VM (Virtual Machine)'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'name'
    _rec_name = 'hub_title'

    hub_id = fields.Char(string='HUB ID', help='Custom ID like HUB001, HUB002')
    name = fields.Char(string='Name', required=True)
    hub_title = fields.Char(string='HUB Title', compute='_compute_hub_title', store=True)
    status = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], string='Status', default='active')
    anydesk_pass = fields.Char(string='AnyDesk + Pass')
    onedrive_mail_pass = fields.Char(string='OneDrive Mail + Pass')
    type_run = fields.Char(string='Type Run')
    program_name = fields.Char(string='Program Name')
    classify = fields.Char(string='Classify')
    
    # Relationships
    temp_server_pc_id = fields.Many2one('sgt.server.pc', string='Select Server PC', 
                                        help='Select Server PC first to filter available Disks')
    disk_id = fields.Many2one('sgt.disk', string='On Disk', ondelete='set null',
                              domain="[('server_pc_id', '=', temp_server_pc_id)]")
    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', related='disk_id.server_pc_id', store=True, readonly=True)
    
    librewolf_profile_ids = fields.One2many('sgt.librewolf.profile', 'hub_vm_id', string='LibreWolf Profiles')
    gmail_ids = fields.Many2many('sgt.gmail', 'gmail_hub_rel', 'hub_id', 'gmail_id',
                                 string='Gmail Accounts')
    
    # Social Media Accounts
    facebook_ids = fields.Many2many('sgt.facebook', 'facebook_hub_rel', 'hub_id', 'facebook_id',
                                    string='Facebook Accounts')
    instagram_ids = fields.Many2many('sgt.instagram', 'instagram_hub_rel', 'hub_id', 'instagram_id',
                                     string='Instagram Accounts')
    thread_ids = fields.Many2many('sgt.thread', 'thread_hub_rel', 'hub_id', 'thread_id',
                                  string='Thread Accounts')
    linkedin_ids = fields.Many2many('sgt.linkedin', 'linkedin_hub_rel', 'hub_id', 'linkedin_id',
                                    string='LinkedIn Accounts')
    tiktok_ids = fields.Many2many('sgt.tiktok', 'tiktok_hub_rel', 'hub_id', 'tiktok_id',
                                  string='TikTok Accounts')
    twitter_ids = fields.Many2many('sgt.twitter', 'twitter_hub_rel', 'hub_id', 'twitter_id',
                                   string='Twitter Accounts')
    youtube_ids = fields.Many2many('sgt.youtube', 'youtube_hub_rel', 'hub_id', 'youtube_id',
                                   string='Youtube Accounts')
    shopee_ids = fields.Many2many('sgt.shopee', 'shopee_hub_rel', 'hub_id', 'shopee_id',
                                  string='Shopee Accounts')
    viber_ids = fields.Many2many('sgt.viber', 'viber_hub_rel', 'hub_id', 'viber_id',
                                 string='Viber Accounts')
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'whatsapp_hub_rel', 'hub_id', 'whatsapp_id',
                                    string='WhatsApp Accounts')
    fanpage_ids = fields.Many2many('sgt.fanpage', 'fanpage_hub_rel', 'hub_id', 'fanpage_id',
                                   string='Fanpage Accounts')
    group_fb_ids = fields.Many2many('sgt.group.fb', 'group_fb_hub_rel', 'hub_id', 'group_fb_id',
                                    string='Group FB Accounts')
    
    # Hierarchy display
    hierarchy_display = fields.Char(string='Location', compute='_compute_hierarchy_display')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('hub_id', 'name')
    def _compute_hub_title(self):
        for record in self:
            parts = []
            if record.hub_id:
                parts.append(record.hub_id)
            if record.name:
                parts.append(record.name)
            record.hub_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this HUB VM"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.hub.vm'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.onchange('disk_id')
    def _onchange_disk_id(self):
        """Auto-fill temp_server_pc_id when disk is selected"""
        if self.disk_id and self.disk_id.server_pc_id:
            self.temp_server_pc_id = self.disk_id.server_pc_id

    @api.onchange('temp_server_pc_id')
    def _onchange_temp_server_pc_id(self):
        """Clear disk_id when server changes"""
        if self.temp_server_pc_id and self.disk_id:
            if self.disk_id.server_pc_id != self.temp_server_pc_id:
                self.disk_id = False

    @api.depends('disk_id', 'disk_id.server_pc_id', 'disk_id.server_pc_id.server_title')
    def _compute_hierarchy_display(self):
        for record in self:
            parts = []
            if record.name:
                parts.append(record.name)
            if record.disk_id:
                parts.append(record.disk_id.disk_title or record.disk_id.name)
            if record.disk_id and record.disk_id.server_pc_id:
                parts.append(record.disk_id.server_pc_id.server_title or record.disk_id.server_pc_id.name)
            record.hierarchy_display = ' → '.join(parts) if parts else ''

    def action_unlink_disk(self):
        """Unlink HUB VM from disk without deleting the HUB VM"""
        self.write({'disk_id': False})
        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def action_add_librewolf_profile(self):
        """Open wizard to add LibreWolf profile to this HUB VM"""
        return {
            'name': 'Add LibreWolf Profile',
            'type': 'ir.actions.act_window',
            'res_model': 'add.librewolf.profile.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_gmail(self):
        """Open wizard to add gmail accounts to this HUB VM"""
        return {
            'name': 'Add Gmail Accounts',
            'type': 'ir.actions.act_window',
            'res_model': 'add.gmail.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_facebook(self):
        """Open wizard to add Facebook accounts to this HUB VM"""
        return {
            'name': 'Add Facebook Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.facebook.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_instagram(self):
        """Open wizard to add Instagram accounts to this HUB VM"""
        return {
            'name': 'Add Instagram Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.instagram.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_thread(self):
        """Open wizard to add Thread accounts to this HUB VM"""
        return {
            'name': 'Add Thread Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.thread.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_linkedin(self):
        """Open wizard to add LinkedIn accounts to this HUB VM"""
        return {
            'name': 'Add LinkedIn Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.linkedin.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_tiktok(self):
        """Open wizard to add TikTok accounts to this HUB VM"""
        return {
            'name': 'Add TikTok Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.tiktok.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_twitter(self):
        """Open wizard to add Twitter accounts to this HUB VM"""
        return {
            'name': 'Add Twitter/X Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.twitter.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_youtube(self):
        """Open wizard to add Youtube accounts to this HUB VM"""
        return {
            'name': 'Add Youtube Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.youtube.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_shopee(self):
        """Open wizard to add Shopee accounts to this HUB VM"""
        return {
            'name': 'Add Shopee Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.shopee.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_viber(self):
        """Open wizard to add Viber accounts to this HUB VM"""
        return {
            'name': 'Add Viber Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.viber.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_whatsapp(self):
        """Open wizard to add WhatsApp accounts to this HUB VM"""
        return {
            'name': 'Add WhatsApp Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.whatsapp.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_fanpage(self):
        """Open wizard to add Fanpage to this HUB VM"""
        return {
            'name': 'Add Fanpage',
            'type': 'ir.actions.act_window',
            'res_model': 'add.fanpage.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    def action_add_group_fb(self):
        """Open wizard to add Group FB to this HUB VM"""
        return {
            'name': 'Add Group FB',
            'type': 'ir.actions.act_window',
            'res_model': 'add.group.fb.to.hub.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_hub_vm_id': self.id}
        }

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(HubVM, self).create(vals_list)
        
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
            'fanpage_ids': ('sgt.fanpage', 'fanpage_title'),
            'group_fb_ids': ('sgt.group.fb', 'group_fb_title'),
        }
        
        for record, vals in zip(records, vals_list):
            # Log creation
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='create',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.hub_title,
                    description=f"Created HUB VM: {record.hub_title}",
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
                                    record_name=record.hub_title,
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
        old_values_list = []
        old_relationships = []
        old_many2one_fields = []
        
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
            'fanpage_ids': ('sgt.fanpage', 'fanpage_title'),
            'group_fb_ids': ('sgt.group.fb', 'group_fb_title'),
        }
        
        # Define Many2one fields to track separately
        many2one_fields = {
            'temp_server_pc_id': ('sgt.server.pc', 'server_title', 'Select Server PC'),
            'disk_id': ('sgt.disk', 'disk_title', 'On Disk'),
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
            
            # Store old Many2one field values
            old_m2o = {}
            for field_name in many2one_fields.keys():
                if field_name in vals:
                    field_value = getattr(record, field_name)
                    old_m2o[field_name] = field_value.id if field_value else False
            old_many2one_fields.append(old_m2o)
        
        result = super(HubVM, self).write(vals)
        
        for record, old_values, old_m2m, old_m2o in zip(self, old_values_list, old_relationships, old_many2one_fields):
            # Log regular field updates
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.hub_title,
                    description=f"Updated HUB VM: {record.hub_title}",
                    old_values=old_values,
                    new_values=vals
                )
            except:
                pass
            
            # Log Many2one field changes separately
            for field_name, (model_name, title_field, display_name) in many2one_fields.items():
                if field_name in vals and field_name in old_m2o:
                    old_id = old_m2o[field_name]
                    new_field_value = getattr(record, field_name)
                    new_id = new_field_value.id if new_field_value else False
                    
                    if old_id != new_id:
                        # Log unlink from old record
                        if old_id:
                            try:
                                old_record = self.env[model_name].browse(old_id)
                                if old_record.exists():
                                    old_name = getattr(old_record, title_field, '') or old_record.name
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='unlink_relation',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.hub_title,
                                        description=f"Removed {display_name}: {old_name}",
                                        relation_model=model_name,
                                        relation_record_id=old_id,
                                        relation_record_name=old_name
                                    )
                            except:
                                pass
                        
                        # Log link to new record
                        if new_id:
                            try:
                                new_record = self.env[model_name].browse(new_id)
                                if new_record.exists():
                                    new_name = getattr(new_record, title_field, '') or new_record.name
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='link',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.hub_title,
                                        description=f"Set {display_name}: {new_name}",
                                        relation_model=model_name,
                                        relation_record_id=new_id,
                                        relation_record_name=new_name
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
                                    record_name=record.hub_title,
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
                                    record_name=record.hub_title,
                                    description=f"Unlinked from {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field, '')}",
                                    relation_model=model_name,
                                    relation_record_id=removed_id,
                                    relation_record_name=getattr(related_record, title_field, '')
                                )
                        except:
                            pass
        
        return result

    def unlink(self):
        records_info = []
        for record in self:
            records_info.append({
                'name': record.hub_title,
                'values': {'hub_id': record.hub_id, 'name': record.name, 'status': record.status}
            })
        
        result = super(HubVM, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted HUB VM: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
