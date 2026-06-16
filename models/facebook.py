from odoo import models, fields, api


class Facebook(models.Model):
    _name = 'sgt.facebook'
    _description = 'Facebook Account'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'fb_name'
    _rec_name = 'fb_title'

    fb_uid = fields.Char(string='FB UID', required=True)
    fb_name = fields.Char(string='FB Name')
    fb_title = fields.Char(string='FB Title', compute='_compute_fb_title', store=True)
    fb_pass = fields.Char(string='FB Password')
    fb_email_id = fields.Many2one('sgt.gmail', string='FB Email',
                                   domain="[('id', 'not in', used_gmail_ids)]",
                                   help='Select Gmail account for Facebook login')
    used_gmail_ids = fields.Many2many('sgt.gmail', compute='_compute_used_gmail_ids',
                                      help='Gmail accounts already used by other Facebook accounts')
    birth_date = fields.Date(string='Birth Date')
    fb_2fa = fields.Char(string='FB 2FA')
    status = fields.Selection([
        ('active', 'Active'),
        ('die', 'Die'),
        ('cp', 'CP')
    ], string='Status', default='active')
    note = fields.Text(string='Note')
    messenger_pin = fields.Char(string='Messenger PIN')
    friend_count = fields.Integer(string='Friends')
    group_count = fields.Integer(string='Groups')
    stt_facebook = fields.Char(string='STT Facebook')
    updated_date = fields.Date(string='Updated Date', default=fields.Date.today)
    
    # Chrome link
    link_chrome_gmail_id = fields.Many2one('sgt.gmail', string='Link Chrome (Gmail)', 
                                           help='Gmail account used for Chrome login')
    
    # Relationships - Many2many for multiple devices
    link_phone_ids = fields.Many2many('sgt.phone', 'facebook_phone_rel', 'facebook_id', 'phone_id',
                                      string='On Phones', help='Can login on multiple phones')
    link_hub_ids = fields.Many2many('sgt.hub.vm', 'facebook_hub_rel', 'facebook_id', 'hub_id',
                                    string='On HUBs', help='Can login on multiple HUBs')
    link_profile_ids = fields.Many2many('sgt.librewolf.profile', 'facebook_profile_rel', 'facebook_id', 'profile_id',
                                        string='On Profiles', help='Can login on multiple LibreWolf Profiles')
    link_server_pc_ids = fields.Many2many('sgt.server.pc', 'facebook_server_rel', 'facebook_id', 'server_id',
                                          string='On Server PCs', help='Can login directly on multiple Server PCs')
    
    # Location display - multiple locations with clickable links
    location = fields.Text(string='Locations', compute='_compute_location', store=True,
                          help='Shows all locations where this Facebook account is logged in')
    location_html = fields.Html(string='Locations (Clickable)', compute='_compute_location_html', store=True,
                               help='Shows all locations with clickable links')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('fb_email_id', 'fb_email_id.gmail_id', 'fb_pass', 'fb_name')
    def _compute_fb_title(self):
        for record in self:
            parts = []
            if record.fb_email_id and record.fb_email_id.gmail_id:
                parts.append(record.fb_email_id.gmail_id)
            if record.fb_pass:
                parts.append(record.fb_pass)
            if record.fb_name:
                parts.append(record.fb_name)
            record.fb_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Facebook Account"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.facebook'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends()
    def _compute_used_gmail_ids(self):
        """Compute list of Gmail accounts already used by other Facebook accounts"""
        for record in self:
            # Find all Facebook accounts except current one that have fb_email_id
            other_facebooks = self.search([('id', '!=', record.id), ('fb_email_id', '!=', False)])
            used_gmails = other_facebooks.mapped('fb_email_id')
            record.used_gmail_ids = [(6, 0, used_gmails.ids)]

    @api.depends('fb_title', 
                 'link_phone_ids', 'link_phone_ids.phone_title', 
                 'link_phone_ids.is_virtual', 'link_phone_ids.disk_id', 
                 'link_phone_ids.disk_id.disk_title',
                 'link_phone_ids.disk_id.server_pc_id', 
                 'link_phone_ids.disk_id.server_pc_id.server_title',
                 'link_hub_ids', 'link_hub_ids.hub_title', 
                 'link_hub_ids.disk_id', 'link_hub_ids.disk_id.disk_title',
                 'link_hub_ids.disk_id.server_pc_id', 
                 'link_hub_ids.disk_id.server_pc_id.server_title',
                 'link_profile_ids', 'link_profile_ids.profile_title',
                 'link_profile_ids.hub_vm_id', 'link_profile_ids.hub_vm_id.hub_title',
                 'link_profile_ids.hub_vm_id.disk_id', 'link_profile_ids.hub_vm_id.disk_id.disk_title',
                 'link_profile_ids.hub_vm_id.disk_id.server_pc_id', 
                 'link_profile_ids.hub_vm_id.disk_id.server_pc_id.server_title',
                 'link_profile_ids.server_pc_id', 'link_profile_ids.server_pc_id.server_title',
                 'link_server_pc_ids', 'link_server_pc_ids.server_title')
    def _compute_location(self):
        for record in self:
            locations = []
            
            # Add locations from all linked phones
            for phone in record.link_phone_ids:
                parts = []
                if record.fb_title:
                    parts.append(record.fb_title)
                if phone.phone_title:
                    parts.append(phone.phone_title)
                if phone.is_virtual and phone.disk_id:
                    if phone.disk_id.disk_title:
                        parts.append(phone.disk_id.disk_title)
                    if phone.disk_id.server_pc_id and phone.disk_id.server_pc_id.server_title:
                        parts.append(phone.disk_id.server_pc_id.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            # Add locations from all linked HUBs
            for hub in record.link_hub_ids:
                parts = []
                if record.fb_title:
                    parts.append(record.fb_title)
                if hub.hub_title:
                    parts.append(hub.hub_title)
                if hub.disk_id and hub.disk_id.disk_title:
                    parts.append(hub.disk_id.disk_title)
                if hub.disk_id and hub.disk_id.server_pc_id and hub.disk_id.server_pc_id.server_title:
                    parts.append(hub.disk_id.server_pc_id.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            # Add locations from all linked LibreWolf Profiles
            for profile in record.link_profile_ids:
                parts = []
                if record.fb_title:
                    parts.append(record.fb_title)
                if profile.profile_title:
                    parts.append(profile.profile_title)
                if profile.hub_vm_id:
                    if profile.hub_vm_id.hub_title:
                        parts.append(profile.hub_vm_id.hub_title)
                    if profile.hub_vm_id.disk_id and profile.hub_vm_id.disk_id.disk_title:
                        parts.append(profile.hub_vm_id.disk_id.disk_title)
                    if profile.hub_vm_id.disk_id and profile.hub_vm_id.disk_id.server_pc_id and profile.hub_vm_id.disk_id.server_pc_id.server_title:
                        parts.append(profile.hub_vm_id.disk_id.server_pc_id.server_title)
                elif profile.server_pc_id:
                    if profile.server_pc_id.server_title:
                        parts.append(profile.server_pc_id.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            # Add locations from all linked Server PCs (direct login)
            for server in record.link_server_pc_ids:
                parts = []
                if record.fb_title:
                    parts.append(record.fb_title)
                if server.server_title:
                    parts.append(server.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            record.location = '\n'.join(locations) if locations else ''
    
    @api.depends('fb_title', 
                 'link_phone_ids', 'link_phone_ids.phone_title', 
                 'link_phone_ids.is_virtual', 'link_phone_ids.disk_id', 
                 'link_phone_ids.disk_id.disk_title',
                 'link_phone_ids.disk_id.server_pc_id', 
                 'link_phone_ids.disk_id.server_pc_id.server_title',
                 'link_hub_ids', 'link_hub_ids.hub_title', 
                 'link_hub_ids.disk_id', 'link_hub_ids.disk_id.disk_title',
                 'link_hub_ids.disk_id.server_pc_id', 
                 'link_hub_ids.disk_id.server_pc_id.server_title',
                 'link_profile_ids', 'link_profile_ids.profile_title',
                 'link_profile_ids.hub_vm_id', 'link_profile_ids.hub_vm_id.hub_title',
                 'link_profile_ids.hub_vm_id.disk_id', 'link_profile_ids.hub_vm_id.disk_id.disk_title',
                 'link_profile_ids.hub_vm_id.disk_id.server_pc_id', 
                 'link_profile_ids.hub_vm_id.disk_id.server_pc_id.server_title',
                 'link_profile_ids.server_pc_id', 'link_profile_ids.server_pc_id.server_title',
                 'link_server_pc_ids', 'link_server_pc_ids.server_title')
    def _compute_location_html(self):
        for record in self:
            locations_html = []
            
            # Add locations from all linked phones
            for phone in record.link_phone_ids:
                parts_html = []
                if record.fb_title:
                    parts_html.append(f'<span style="font-weight: bold;">{record.fb_title}</span>')
                if phone.phone_title:
                    phone_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.phone" data-oe-id="{phone.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{phone.phone_title}</a>'
                    parts_html.append(phone_link)
                if phone.is_virtual and phone.disk_id:
                    if phone.disk_id.disk_title:
                        disk_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.disk" data-oe-id="{phone.disk_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{phone.disk_id.disk_title}</a>'
                        parts_html.append(disk_link)
                    if phone.disk_id.server_pc_id and phone.disk_id.server_pc_id.server_title:
                        server_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.server.pc" data-oe-id="{phone.disk_id.server_pc_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{phone.disk_id.server_pc_id.server_title}</a>'
                        parts_html.append(server_link)
                if parts_html:
                    locations_html.append(' → '.join(parts_html))
            
            # Add locations from all linked HUBs
            for hub in record.link_hub_ids:
                parts_html = []
                if record.fb_title:
                    parts_html.append(f'<span style="font-weight: bold;">{record.fb_title}</span>')
                if hub.hub_title:
                    hub_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.hub.vm" data-oe-id="{hub.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{hub.hub_title}</a>'
                    parts_html.append(hub_link)
                if hub.disk_id and hub.disk_id.disk_title:
                    disk_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.disk" data-oe-id="{hub.disk_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{hub.disk_id.disk_title}</a>'
                    parts_html.append(disk_link)
                if hub.disk_id and hub.disk_id.server_pc_id and hub.disk_id.server_pc_id.server_title:
                    server_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.server.pc" data-oe-id="{hub.disk_id.server_pc_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{hub.disk_id.server_pc_id.server_title}</a>'
                    parts_html.append(server_link)
                if parts_html:
                    locations_html.append(' → '.join(parts_html))
            
            # Add locations from all linked LibreWolf Profiles
            for profile in record.link_profile_ids:
                parts_html = []
                if record.fb_title:
                    parts_html.append(f'<span style="font-weight: bold;">{record.fb_title}</span>')
                if profile.profile_title:
                    profile_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.librewolf.profile" data-oe-id="{profile.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{profile.profile_title}</a>'
                    parts_html.append(profile_link)
                if profile.hub_vm_id:
                    if profile.hub_vm_id.hub_title:
                        hub_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.hub.vm" data-oe-id="{profile.hub_vm_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{profile.hub_vm_id.hub_title}</a>'
                        parts_html.append(hub_link)
                    if profile.hub_vm_id.disk_id and profile.hub_vm_id.disk_id.disk_title:
                        disk_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.disk" data-oe-id="{profile.hub_vm_id.disk_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{profile.hub_vm_id.disk_id.disk_title}</a>'
                        parts_html.append(disk_link)
                    if profile.hub_vm_id.disk_id and profile.hub_vm_id.disk_id.server_pc_id and profile.hub_vm_id.disk_id.server_pc_id.server_title:
                        server_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.server.pc" data-oe-id="{profile.hub_vm_id.disk_id.server_pc_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{profile.hub_vm_id.disk_id.server_pc_id.server_title}</a>'
                        parts_html.append(server_link)
                elif profile.server_pc_id:
                    if profile.server_pc_id.server_title:
                        server_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.server.pc" data-oe-id="{profile.server_pc_id.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{profile.server_pc_id.server_title}</a>'
                        parts_html.append(server_link)
                if parts_html:
                    locations_html.append(' → '.join(parts_html))
            
            # Add locations from all linked Server PCs (direct login)
            for server in record.link_server_pc_ids:
                parts_html = []
                if record.fb_title:
                    parts_html.append(f'<span style="font-weight: bold;">{record.fb_title}</span>')
                if server.server_title:
                    server_link = f'<a href="#" onclick="return false;" data-oe-model="sgt.server.pc" data-oe-id="{server.id}" style="color: #007cba; text-decoration: underline; cursor: pointer;">{server.server_title}</a>'
                    parts_html.append(server_link)
                if parts_html:
                    locations_html.append(' → '.join(parts_html))
            
            html_content = '<br/>'.join(locations_html) if locations_html else ''
            record.location_html = html_content
    # ==================== LOGGING TRIGGERS ====================
    
    def _log_activity(self, action_type, description=None, old_values=None, new_values=None):
        """Helper method to log activities"""
        try:
            self.env['sgt.activity.log'].log_activity(
                action_type=action_type,
                model_name=self._name,
                record_id=self.id,
                record_name=self.fb_title or self.fb_name,
                description=description,
                old_values=old_values,
                new_values=new_values
            )
        except Exception as e:
            # Don't break main operation if logging fails
            import logging
            _logger = logging.getLogger(__name__)
            _logger.error(f"Failed to log activity for {self._name}: {e}")

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(Facebook, self).create(vals_list)
        
        # Define Many2many relationship fields to track
        m2m_fields = {
            'link_phone_ids': ('sgt.phone', 'phone_title'),
            'link_hub_ids': ('sgt.hub.vm', 'hub_title'),
            'link_profile_ids': ('sgt.librewolf.profile', 'profile_title'),
            'link_server_pc_ids': ('sgt.server.pc', 'server_title'),
        }
        
        for record, vals in zip(records, vals_list):
            # Log creation
            record._log_activity(
                action_type='create',
                description=f"Created Facebook Account: {record.fb_title or record.fb_name}",
                new_values=vals
            )
            
            # Log initial Many2many relationships created during creation
            for field_name, (model_name, title_field) in m2m_fields.items():
                if field_name in vals:
                    # Get the IDs that were linked during creation
                    linked_ids = getattr(record, field_name).ids
                    for linked_id in linked_ids:
                        try:
                            related_record = self.env[model_name].browse(linked_id)
                            if related_record.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='link',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.fb_title or record.fb_name,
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
        # Store old values before update
        old_values_list = []
        old_relationships = []
        old_many2one_fields = []
        
        # Define Many2many relationship fields to track
        m2m_fields = {
            'link_phone_ids': ('sgt.phone', 'phone_title'),
            'link_hub_ids': ('sgt.hub.vm', 'hub_title'),
            'link_profile_ids': ('sgt.librewolf.profile', 'profile_title'),
            'link_server_pc_ids': ('sgt.server.pc', 'server_title'),
        }
        
        # Define Many2one fields to track separately
        many2one_fields = {
            'fb_email_id': ('sgt.gmail', 'gmail_title', 'FB Email'),
            'link_chrome_gmail_id': ('sgt.gmail', 'gmail_title', 'Link Chrome (Gmail)'),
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
        
        # Perform the actual update
        result = super(Facebook, self).write(vals)
        
        # Check if fields that trigger fb_title computation have changed
        fb_title_trigger_fields = ['fb_email_id', 'fb_pass', 'fb_name']
        fb_title_changed = any(field in vals for field in fb_title_trigger_fields)
        
        # Log the changes - log when fb_title changes OR when fields that trigger fb_title change
        # This ensures log is written immediately when user changes these fields
        # Also log when relationships change
        should_log = 'fb_title' in vals or fb_title_changed or any(
            field_name in vals for field_name in [
                'link_phone_ids', 'link_hub_ids', 'link_profile_ids', 'link_server_pc_ids'
            ]
        )
        
        # Also log when other important fields change (not part of fb_title computation)
        other_important_fields = ['status', 'birth_date', 'fb_2fa', 'messenger_pin', 
                                  'friend_count', 'group_count', 'stt_facebook', 
                                  'updated_date', 'note', 'link_chrome_gmail_id']
        if any(field in vals for field in other_important_fields):
            should_log = True
        
        if should_log:
            # Log the changes
            for record, old_values, old_m2m, old_m2o in zip(self, old_values_list, old_relationships, old_many2one_fields):
                # Log regular field updates (excluding Many2one fields that we'll log separately)
                record._log_activity(
                    action_type='write',
                    description=f"Updated Facebook Account: {record.fb_title or record.fb_name}",
                    old_values=old_values,
                    new_values=vals
                )
                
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
                                        self.env['sgt.activity.log'].log_activity(
                                            action_type='unlink_relation',
                                            model_name=self._name,
                                            record_id=record.id,
                                            record_name=record.fb_title or record.fb_name,
                                            description=f"Removed {display_name}: {getattr(old_record, title_field, '')}",
                                            relation_model=model_name,
                                            relation_record_id=old_id,
                                            relation_record_name=getattr(old_record, title_field, '')
                                        )
                                except:
                                    pass
                            
                            # Log link to new record
                            if new_id:
                                try:
                                    new_record = self.env[model_name].browse(new_id)
                                    if new_record.exists():
                                        self.env['sgt.activity.log'].log_activity(
                                            action_type='link',
                                            model_name=self._name,
                                            record_id=record.id,
                                            record_name=record.fb_title or record.fb_name,
                                            description=f"Set {display_name}: {getattr(new_record, title_field, '')}",
                                            relation_model=model_name,
                                            relation_record_id=new_id,
                                            relation_record_name=getattr(new_record, title_field, '')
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
                                        record_name=record.fb_title or record.fb_name,
                                        description=f"Linked to {model_name.split('.')[-1].title()}: {getattr(related_record, title_field, '')}",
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
                                        record_name=record.fb_title or record.fb_name,
                                        description=f"Unlinked from {model_name.split('.')[-1].title()}: {getattr(related_record, title_field, '')}",
                                        relation_model=model_name,
                                        relation_record_id=removed_id,
                                        relation_record_name=getattr(related_record, title_field, '')
                                    )
                            except:
                                pass
        
        return result

    def unlink(self):
        """Override unlink to log record deletion"""
        # Store values before deletion
        records_info = []
        for record in self:
            records_info.append({
                'name': record.fb_title or record.fb_name,
                'values': {
                    'fb_uid': record.fb_uid,
                    'fb_name': record.fb_name,
                    'fb_email_id': record.fb_email_id.gmail_id if record.fb_email_id else None,
                    'status': record.status
                }
            })
        
        # Perform deletion
        result = super(Facebook, self).unlink()
        
        # Log deletion
        for record_info in records_info:
            self.env['sgt.activity.log'].log_activity(
                action_type='unlink',
                model_name=self._name,
                record_id=0,  # Record no longer exists
                record_name=record_info['name'],
                description=f"Deleted Facebook Account: {record_info['name']}",
                old_values=record_info['values']
            )
        
        return result