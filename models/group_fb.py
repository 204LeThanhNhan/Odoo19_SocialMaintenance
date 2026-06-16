from odoo import models, fields, api


class GroupFB(models.Model):
    _name = 'sgt.group.fb'
    _description = 'Facebook Group'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'group_title'
    _rec_name = 'group_title'

    group_name = fields.Char(string='Group Name', required=True)
    group_id = fields.Char(string='Group ID')
    group_title = fields.Char(string='Group Title', compute='_compute_group_title', store=True)
    link_group = fields.Char(string='Link Group')
    note = fields.Text(string='Note')
    image_group = fields.Binary(string='Group Image')
    member_count = fields.Integer(string='Members')
    owner_info = fields.Char(string='Owner Info')
    status = fields.Char(string='Status')
    day = fields.Date(string='Date')
    group_category = fields.Selection([
        ('business', 'Business'),
        ('entertainment', 'Entertainment'),
        ('education', 'Education'),
        ('technology', 'Technology'),
        ('lifestyle', 'Lifestyle'),
        ('sports', 'Sports'),
        ('news', 'News'),
        ('community', 'Community'),
        ('other', 'Other')
    ], string='Group Category')
    
    # Relationships
    link_fanpage_id = fields.Many2one('sgt.fanpage', string='Link Fanpage', ondelete='set null')
    link_phone_ids = fields.Many2many('sgt.phone', string='On Phones')
    link_hub_ids = fields.Many2many('sgt.hub.vm', string='On HUBs')
    link_profile_ids = fields.Many2many('sgt.librewolf.profile', string='On LibreWolf Profiles')
    link_server_pc_ids = fields.Many2many('sgt.server.pc', string='On Server PCs')
    
    # Location display
    location = fields.Text(string='Location', compute='_compute_location', store=True,
                          help='Shows full hierarchy from Group FB to devices')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('group_name', 'group_id')
    def _compute_group_title(self):
        for record in self:
            parts = []
            if record.group_name:
                parts.append(record.group_name)
            if record.group_id:
                parts.append(record.group_id)
            record.group_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Group FB"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.group.fb'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends('group_title', 'link_phone_ids', 'link_hub_ids', 'link_profile_ids', 'link_server_pc_ids',
                 'link_phone_ids.phone_title', 'link_hub_ids.hub_title', 'link_hub_ids.disk_id.disk_title',
                 'link_hub_ids.disk_id.server_pc_id.server_title', 'link_profile_ids.profile_title',
                 'link_profile_ids.hub_vm_id.hub_title', 'link_profile_ids.hub_vm_id.disk_id.disk_title',
                 'link_profile_ids.hub_vm_id.disk_id.server_pc_id.server_title',
                 'link_server_pc_ids.server_title')
    def _compute_location(self):
        for record in self:
            locations = []
            
            # Group FB → Phone
            for phone in record.link_phone_ids:
                parts = []
                if record.group_title:
                    parts.append(record.group_title)
                if phone.phone_title:
                    parts.append(phone.phone_title)
                if parts:
                    locations.append(' -> '.join(parts))
            
            # Group FB → HUB → Disk → Server PC
            for hub in record.link_hub_ids:
                parts = []
                if record.group_title:
                    parts.append(record.group_title)
                if hub.hub_title:
                    parts.append(hub.hub_title)
                if hub.disk_id and hub.disk_id.disk_title:
                    parts.append(hub.disk_id.disk_title)
                if hub.disk_id and hub.disk_id.server_pc_id and hub.disk_id.server_pc_id.server_title:
                    parts.append(hub.disk_id.server_pc_id.server_title)
                if parts:
                    locations.append(' -> '.join(parts))
            
            # Group FB → LibreWolf Profile → HUB → Disk → Server PC
            for profile in record.link_profile_ids:
                parts = []
                if record.group_title:
                    parts.append(record.group_title)
                if profile.profile_title:
                    parts.append(profile.profile_title)
                if profile.hub_vm_id and profile.hub_vm_id.hub_title:
                    parts.append(profile.hub_vm_id.hub_title)
                if profile.hub_vm_id and profile.hub_vm_id.disk_id and profile.hub_vm_id.disk_id.disk_title:
                    parts.append(profile.hub_vm_id.disk_id.disk_title)
                if profile.hub_vm_id and profile.hub_vm_id.disk_id and profile.hub_vm_id.disk_id.server_pc_id and profile.hub_vm_id.disk_id.server_pc_id.server_title:
                    parts.append(profile.hub_vm_id.disk_id.server_pc_id.server_title)
                if parts:
                    locations.append(' -> '.join(parts))
            
            # Group FB → Server PC
            for server in record.link_server_pc_ids:
                parts = []
                if record.group_title:
                    parts.append(record.group_title)
                if server.server_title:
                    parts.append(server.server_title)
                if parts:
                    locations.append(' -> '.join(parts))
            
            record.location = '\n'.join(locations) if locations else ''

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        records = super(GroupFB, self).create(vals_list)
        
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
                    record_name=record.group_title,
                    description=f"Created Group FB: {record.group_title}",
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
                                    record_name=record.group_title,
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
            'link_fanpage_id': ('sgt.fanpage', 'fanpage_title', 'Link Fanpage'),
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
        
        result = super(GroupFB, self).write(vals)
        
        for record, old_values, old_m2m, old_m2o in zip(self, old_values_list, old_relationships, old_many2one_fields):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.group_title,
                    description=f"Updated Group FB: {record.group_title}",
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
                                        record_name=record.group_title,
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
                                        record_name=record.group_title,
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
                                    record_name=record.group_title,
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
                                    record_name=record.group_title,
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
                'name': record.group_title,
                'values': {'group_name': record.group_name, 'group_id': record.group_id}
            })
        
        result = super(GroupFB, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Group FB: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
