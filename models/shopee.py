from odoo import models, fields, api


class Shopee(models.Model):
    _name = 'sgt.shopee'
    _description = 'Shopee Account'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'shopee_title'
    _rec_name = 'shopee_title'

    shopee_id = fields.Char(string='Shopee ID', required=True, help='Shopee account ID')
    shopee_title = fields.Char(string='Shopee Title', compute='_compute_shopee_title', store=True)
    shopee_pass = fields.Char(string='Password')
    status = fields.Selection([
        ('active', 'Active'),
        ('die', 'Die'),
        ('cp', 'CP')
    ], string='Status', default='active')
    note = fields.Text(string='Note')
    day = fields.Date(string='Date')
    
    # Relationships
    link_fb_id = fields.Many2one('sgt.facebook', string='Link Facebook',
                                 help='Facebook account - does not affect location')
    link_gmail_id = fields.Many2one('sgt.gmail', string='Link Gmail', 
                                    help='Gmail for Google login - auto-fills ID but does not affect location')
    link_sdt_id = fields.Many2one('sgt.sdt', string='Link SĐT',
                                  help='Phone number - does not affect location')
    link_phone_ids = fields.Many2many('sgt.phone', 'shopee_phone_rel', 'shopee_id', 'phone_id',
                                      string='On Phones', help='Can login on multiple phones')
    link_hub_ids = fields.Many2many('sgt.hub.vm', 'shopee_hub_rel', 'shopee_id', 'hub_id',
                                    string='On HUBs', help='Can login on multiple HUBs')
    link_profile_ids = fields.Many2many('sgt.librewolf.profile', 'shopee_profile_rel', 'shopee_id', 'profile_id',
                                        string='On Profiles', help='Can login on multiple LibreWolf Profiles')
    link_server_pc_ids = fields.Many2many('sgt.server.pc', 'shopee_server_pc_rel', 'shopee_id', 'server_pc_id',
                                          string='On Server PCs', help='Can login on multiple Server PCs')
    
    # Location display - multiple locations
    location = fields.Text(string='Locations', compute='_compute_location', store=True,
                          help='Shows all locations where this Shopee account is logged in')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.onchange('link_fb_id')
    def _onchange_link_fb_id(self):
        """Auto-fill Shopee ID when Facebook is selected"""
        if self.link_fb_id and self.link_fb_id.fb_email_id and self.link_fb_id.fb_email_id.gmail_id:
            self.shopee_id = self.link_fb_id.fb_email_id.gmail_id

    @api.onchange('link_gmail_id')
    def _onchange_link_gmail_id(self):
        """Auto-fill Shopee ID when Gmail is selected"""
        if self.link_gmail_id and self.link_gmail_id.gmail_id:
            self.shopee_id = self.link_gmail_id.gmail_id

    @api.onchange('link_sdt_id')
    def _onchange_link_sdt_id(self):
        """Auto-fill Shopee ID when SĐT is selected"""
        if self.link_sdt_id and self.link_sdt_id.phone_number:
            self.shopee_id = self.link_sdt_id.phone_number

    @api.depends('shopee_id', 'shopee_pass', 'link_sdt_id', 'link_sdt_id.phone_number')
    def _compute_shopee_title(self):
        for record in self:
            parts = []
            if record.shopee_id:
                parts.append(record.shopee_id)
            if record.shopee_pass:
                parts.append(record.shopee_pass)
            if record.link_sdt_id and record.link_sdt_id.phone_number:
                parts.append(record.link_sdt_id.phone_number)
            record.shopee_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Shopee Account"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.shopee'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends('shopee_title', 'link_phone_ids', 'link_phone_ids.phone_title', 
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
                if record.shopee_title:
                    parts.append(record.shopee_title)
                if phone.phone_title:
                    parts.append(phone.phone_title)
                # Nếu phone ảo, tiếp tục đến Server PC qua Disk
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
                if record.shopee_title:
                    parts.append(record.shopee_title)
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
                if record.shopee_title:
                    parts.append(record.shopee_title)
                if profile.profile_title:
                    parts.append(profile.profile_title)
                # Profile có thể ở HUB hoặc Server PC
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
            
            # Add locations from all linked Server PCs
            for server in record.link_server_pc_ids:
                parts = []
                if record.shopee_title:
                    parts.append(record.shopee_title)
                if server.server_title:
                    parts.append(server.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            # Join all locations with newline
            record.location = '\n'.join(locations) if locations else ''

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        records = super(Shopee, self).create(vals_list)
        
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
                    record_name=record.shopee_title,
                    description=f"Created Shopee: {record.shopee_title}",
                    new_values=vals
                )
            except:
                pass
            
            for field_name, (model_name, title_field_rel) in m2m_fields.items():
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
                                    record_name=record.shopee_title,
                                    description=f"Linked to {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field_rel, '')}",
                                    relation_model=model_name,
                                    relation_record_id=linked_id,
                                    relation_record_name=getattr(related_record, title_field_rel, '')
                                )
                        except:
                            pass
        return records

    def write(self, vals):
        old_values_list = []
        old_relationships = []
        old_many2one_fields = []
        
        m2m_fields = {
            'link_phone_ids': ('sgt.phone', 'phone_title'),
            'link_hub_ids': ('sgt.hub.vm', 'hub_title'),
            'link_profile_ids': ('sgt.librewolf.profile', 'profile_title'),
            'link_server_pc_ids': ('sgt.server.pc', 'server_title'),
        }
        
        # Define Many2one fields to track separately
        many2one_fields = {
            'link_fb_id': ('sgt.facebook', 'fb_title', 'Link Facebook'),
            'link_gmail_id': ('sgt.gmail', 'gmail_title', 'Link Gmail'),
            'link_sdt_id': ('sgt.sdt', 'phone_number', 'Link SĐT'),
        }
        
        for record in self:
            old_values = {}
            for field in vals.keys():
                if hasattr(record, field):
                    old_values[field] = getattr(record, field)
            old_values_list.append(old_values)
            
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
        
        result = super(Shopee, self).write(vals)
        
        for record, old_values, old_m2m, old_m2o in zip(self, old_values_list, old_relationships, old_many2one_fields):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.shopee_title,
                    description=f"Updated Shopee: {record.shopee_title}",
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
                                    self.env['sgt.activity.log'].log_activity(
                                        action_type='unlink_relation',
                                        model_name=self._name,
                                        record_id=record.id,
                                        record_name=record.shopee_title,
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
                                        record_name=record.shopee_title,
                                        description=f"Set {display_name}: {getattr(new_record, title_field, '')}",
                                        relation_model=model_name,
                                        relation_record_id=new_id,
                                        relation_record_name=getattr(new_record, title_field, '')
                                    )
                            except:
                                pass
            
            # Log Many2many relationship changes
                if field_name in vals and field_name in old_m2m:
                    old_ids = set(old_m2m[field_name])
                    new_ids = set(getattr(record, field_name).ids)
                    
                    added_ids = new_ids - old_ids
                    for added_id in added_ids:
                        try:
                            related_record = self.env[model_name].browse(added_id)
                            if related_record.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='link',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.shopee_title,
                                    description=f"Linked to {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field_rel, '')}",
                                    relation_model=model_name,
                                    relation_record_id=added_id,
                                    relation_record_name=getattr(related_record, title_field_rel, '')
                                )
                        except:
                            pass
                    
                    removed_ids = old_ids - new_ids
                    for removed_id in removed_ids:
                        try:
                            related_record = self.env[model_name].browse(removed_id)
                            if related_record.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='unlink_relation',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.shopee_title,
                                    description=f"Unlinked from {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field_rel, '')}",
                                    relation_model=model_name,
                                    relation_record_id=removed_id,
                                    relation_record_name=getattr(related_record, title_field_rel, '')
                                )
                        except:
                            pass
        return result

    def unlink(self):
        records_info = []
        for record in self:
            records_info.append({
                'name': record.shopee_title,
                'values': {'shopee_id': record.shopee_id, 'status': record.status}
            })
        
        result = super(Shopee, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Shopee: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
