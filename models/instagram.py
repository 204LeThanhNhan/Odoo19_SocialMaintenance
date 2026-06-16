from odoo import models, fields, api


class Instagram(models.Model):
    _name = 'sgt.instagram'
    _description = 'Instagram Account'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'ig_name'
    _rec_name = 'ig_title'

    ig_username = fields.Char(string='IG Username', required=True)
    ig_name = fields.Char(string='Name')
    ig_title = fields.Char(string='IG Title', compute='_compute_ig_title', store=True)
    ig_pass = fields.Char(string='Password')
    status = fields.Selection([
        ('active', 'Active'),
        ('die', 'Die'),
        ('cp', 'CP')
    ], string='Status', default='active')
    two_fa = fields.Char(string='2FA')
    day = fields.Date(string='Date')
    notes = fields.Text(string='Notes')
    
    # Relationships
    link_gmail_id = fields.Many2one('sgt.gmail', string='Link Gmail',
                                    domain="[('id', 'not in', used_gmail_ids)]",
                                    help='Gmail for login - does not affect location')
    used_gmail_ids = fields.Many2many('sgt.gmail', compute='_compute_used_gmail_ids',
                                      help='Gmail accounts already used by other Instagram accounts')
    link_phone_ids = fields.Many2many('sgt.phone', 'instagram_phone_rel', 'instagram_id', 'phone_id',
                                      string='On Phones', help='Can login on multiple phones')
    link_hub_ids = fields.Many2many('sgt.hub.vm', 'instagram_hub_rel', 'instagram_id', 'hub_id',
                                    string='On HUBs', help='Can login on multiple HUBs')
    link_profile_ids = fields.Many2many('sgt.librewolf.profile', 'instagram_profile_rel', 'instagram_id', 'profile_id',
                                        string='On Profiles', help='Can login on multiple LibreWolf Profiles')
    link_server_pc_ids = fields.Many2many('sgt.server.pc', 'instagram_server_rel', 'instagram_id', 'server_id',
                                          string='On Server PCs', help='Can login directly on multiple Server PCs')
    
    # Location display - multiple locations
    location = fields.Text(string='Locations', compute='_compute_location', store=True,
                          help='Shows all locations where this Instagram account is logged in')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('ig_username', 'ig_name', 'ig_pass')
    def _compute_ig_title(self):
        for record in self:
            parts = []
            if record.ig_username:
                parts.append(record.ig_username)
            if record.ig_name:
                parts.append(record.ig_name)
            if record.ig_pass:
                parts.append(record.ig_pass)
            record.ig_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Instagram Account"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.instagram'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends()
    def _compute_used_gmail_ids(self):
        """Compute list of Gmail accounts already used by other Instagram accounts"""
        for record in self:
            # Find all Instagram accounts except current one that have link_gmail_id
            other_instagrams = self.search([('id', '!=', record.id), ('link_gmail_id', '!=', False)])
            used_gmails = other_instagrams.mapped('link_gmail_id')
            record.used_gmail_ids = [(6, 0, used_gmails.ids)]

    @api.depends('ig_title', 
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
                if record.ig_title:
                    parts.append(record.ig_title)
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
                if record.ig_title:
                    parts.append(record.ig_title)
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
                if record.ig_title:
                    parts.append(record.ig_title)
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
                if record.ig_title:
                    parts.append(record.ig_title)
                if server.server_title:
                    parts.append(server.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            record.location = '\n'.join(locations) if locations else ''
    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(Instagram, self).create(vals_list)
        
        # Define Many2many relationship fields to track
        m2m_fields = {
            'link_phone_ids': ('sgt.phone', 'phone_title'),
            'link_hub_ids': ('sgt.hub.vm', 'hub_title'),
            'link_profile_ids': ('sgt.librewolf.profile', 'profile_title'),
            'link_server_pc_ids': ('sgt.server.pc', 'server_title'),
        }
        
        for record, vals in zip(records, vals_list):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='create',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.ig_title or record.ig_username,
                    description=f"Created Instagram Account: {record.ig_title or record.ig_username}",
                    new_values=vals
                )
            except:
                pass  # Don't break main operation if logging fails
            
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
                                    record_name=record.ig_title or record.ig_username,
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
            'link_gmail_id': ('sgt.gmail', 'gmail_title', 'Link Gmail'),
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
        
        result = super(Instagram, self).write(vals)
        
        # Log changes
        for record, old_values, old_m2m, old_m2o in zip(self, old_values_list, old_relationships, old_many2one_fields):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.ig_title or record.ig_username,
                    description=f"Updated Instagram Account: {record.ig_title or record.ig_username}",
                    old_values=old_values,
                    new_values=vals
                )
            except:
                pass  # Don't break main operation if logging fails
            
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
                                        record_name=record.ig_title or record.ig_username,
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
                                        record_name=record.ig_title or record.ig_username,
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
                                    record_name=record.ig_title or record.ig_username,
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
                                    record_name=record.ig_title or record.ig_username,
                                    description=f"Unlinked from {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field, '')}",
                                    relation_model=model_name,
                                    relation_record_id=removed_id,
                                    relation_record_name=getattr(related_record, title_field, '')
                                )
                        except:
                            pass
        
        return result

    def unlink(self):
        """Override unlink to log record deletion"""
        records_info = []
        for record in self:
            records_info.append({
                'name': record.ig_title or record.ig_username,
                'values': {'ig_username': record.ig_username, 'status': record.status}
            })
        
        result = super(Instagram, self).unlink()
        
        # Log deletion
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Instagram Account: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass  # Don't break main operation if logging fails
        
        return result