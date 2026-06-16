from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Zalo(models.Model):
    _name = 'sgt.zalo'
    _description = 'Zalo Account'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'zalo_name'
    _rec_name = 'zalo_title'

    zalo_name = fields.Char(string='Name', required=True)
    sdt_id = fields.Many2one('sgt.sdt', string='Zalo Number', required=True,
                             help='Phone number for this Zalo account - does not affect location')
    zalo_title = fields.Char(string='Zalo Title', compute='_compute_zalo_title', store=True)
    zalo_pass = fields.Char(string='Zalo Password')
    pass_backup = fields.Char(string='Backup Password')
    status = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], string='Status', default='active')
    contact = fields.Char(string='Contact')
    note = fields.Text(string='Note')
    
    # Relationships
    link_phone_id = fields.Many2one('sgt.phone', string='On Phone',
                                    help='Phone where Zalo is logged in')
    link_hub_ids = fields.Many2many('sgt.hub.vm', 'zalo_hub_rel', 'zalo_id', 'hub_id',
                                    string='On HUBs', help='Can login on multiple HUBs')
    link_profile_ids = fields.Many2many('sgt.librewolf.profile', 'zalo_profile_rel', 'zalo_id', 'profile_id',
                                        string='On Profiles', help='Can login on multiple LibreWolf Profiles')
    link_server_pc_ids = fields.Many2many('sgt.server.pc', 'zalo_server_rel', 'zalo_id', 'server_id',
                                          string='On Server PCs', help='Can login directly on multiple Server PCs')
    link_hr = fields.Many2one('hr.employee', string='Assigned To')
    on_project = fields.Char(string='On Project')
    on_part = fields.Char(string='On Part')
    on_department = fields.Char(string='On Department')
    
    # Location display - multiple locations
    location = fields.Text(string='Locations', compute='_compute_location', store=True,
                          help='Shows all locations where this Zalo account is logged in')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.constrains('sdt_id')
    def _check_unique_sdt(self):
        for record in self:
            if record.sdt_id:
                existing = self.search([('sdt_id', '=', record.sdt_id.id), ('id', '!=', record.id)])
                if existing:
                    raise ValidationError(f'Phone number {record.sdt_id.phone_number} already has a Zalo account!')

    @api.depends('zalo_title', 
                 'link_phone_id', 'link_phone_id.phone_title', 
                 'link_phone_id.is_virtual', 'link_phone_id.disk_id', 
                 'link_phone_id.disk_id.disk_title',
                 'link_phone_id.disk_id.server_pc_id', 
                 'link_phone_id.disk_id.server_pc_id.server_title',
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
            
            # Add location from linked phone (only one phone)
            if record.link_phone_id:
                parts = []
                if record.zalo_title:
                    parts.append(record.zalo_title)
                if record.link_phone_id.phone_title:
                    parts.append(record.link_phone_id.phone_title)
                if record.link_phone_id.is_virtual and record.link_phone_id.disk_id:
                    if record.link_phone_id.disk_id.disk_title:
                        parts.append(record.link_phone_id.disk_id.disk_title)
                    if record.link_phone_id.disk_id.server_pc_id and record.link_phone_id.disk_id.server_pc_id.server_title:
                        parts.append(record.link_phone_id.disk_id.server_pc_id.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            # Add locations from all linked HUBs
            for hub in record.link_hub_ids:
                parts = []
                if record.zalo_title:
                    parts.append(record.zalo_title)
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
                if record.zalo_title:
                    parts.append(record.zalo_title)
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
                if record.zalo_title:
                    parts.append(record.zalo_title)
                if server.server_title:
                    parts.append(server.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            record.location = '\n'.join(locations) if locations else ''

    @api.depends('sdt_id', 'sdt_id.phone_number', 'zalo_name')
    def _compute_zalo_title(self):
        for record in self:
            parts = []
            if record.sdt_id and record.sdt_id.phone_number:
                parts.append(record.sdt_id.phone_number)
            if record.zalo_name:
                parts.append(record.zalo_name)
            record.zalo_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Zalo Account"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.zalo'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        records = super(Zalo, self).create(vals_list)
        
        m2m_fields = {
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
                    record_name=record.zalo_title,
                    description=f"Created Zalo: {record.zalo_title}",
                    new_values=vals
                )
            except:
                pass
            
            # Log link_phone_id (Many2one)
            if 'link_phone_id' in vals and vals['link_phone_id']:
                try:
                    phone = self.env['sgt.phone'].browse(vals['link_phone_id'])
                    if phone.exists():
                        self.env['sgt.activity.log'].log_activity(
                            action_type='link',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.zalo_title,
                            description=f"Linked to Phone: {phone.phone_title}",
                            relation_model='sgt.phone',
                            relation_record_id=phone.id,
                            relation_record_name=phone.phone_title
                        )
                except:
                    pass
            
            # Log Many2many relationships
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
                                    record_name=record.zalo_title,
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
            'link_hub_ids': ('sgt.hub.vm', 'hub_title'),
            'link_profile_ids': ('sgt.librewolf.profile', 'profile_title'),
            'link_server_pc_ids': ('sgt.server.pc', 'server_title'),
        }
        
        # Define Many2one fields to track separately
        many2one_fields = {
            'sdt_id': ('sgt.sdt', 'phone_number', 'Zalo Number'),
            'link_hr': ('hr.employee', 'name', 'Assigned To'),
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
        
        result = super(Zalo, self).write(vals)
        
        for record, old_values, old_m2m, old_m2o in zip(self, old_values_list, old_relationships, old_many2one_fields):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.zalo_title,
                    description=f"Updated Zalo: {record.zalo_title}",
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
                                        record_name=record.zalo_title,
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
                                        record_name=record.zalo_title,
                                        description=f"Set {display_name}: {getattr(new_record, title_field, '')}",
                                        relation_model=model_name,
                                        relation_record_id=new_id,
                                        relation_record_name=getattr(new_record, title_field, '')
                                    )
                            except:
                                pass
            
            # Log link_phone_id changes (Many2one) - keeping old logic for backward compatibility
            if 'link_phone_id' in vals:
                old_phone_id = old_values.get('link_phone_id')
                new_phone_id = vals['link_phone_id']
                
                if old_phone_id and not new_phone_id:
                    # Unlinked
                    try:
                        phone = self.env['sgt.phone'].browse(old_phone_id.id if hasattr(old_phone_id, 'id') else old_phone_id)
                        if phone.exists():
                            self.env['sgt.activity.log'].log_activity(
                                action_type='unlink_relation',
                                model_name=self._name,
                                record_id=record.id,
                                record_name=record.zalo_title,
                                description=f"Unlinked from Phone: {phone.phone_title}",
                                relation_model='sgt.phone',
                                relation_record_id=phone.id,
                                relation_record_name=phone.phone_title
                            )
                    except:
                        pass
                elif new_phone_id and (not old_phone_id or (hasattr(old_phone_id, 'id') and old_phone_id.id != new_phone_id)):
                    # Linked
                    try:
                        phone = self.env['sgt.phone'].browse(new_phone_id)
                        if phone.exists():
                            self.env['sgt.activity.log'].log_activity(
                                action_type='link',
                                model_name=self._name,
                                record_id=record.id,
                                record_name=record.zalo_title,
                                description=f"Linked to Phone: {phone.phone_title}",
                                relation_model='sgt.phone',
                                relation_record_id=phone.id,
                                relation_record_name=phone.phone_title
                            )
                    except:
                        pass
            
            # Log Many2many relationship changes
            for field_name, (model_name, title_field_rel) in m2m_fields.items():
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
                                    record_name=record.zalo_title,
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
                                    record_name=record.zalo_title,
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
                'name': record.zalo_title,
                'values': {'zalo_name': record.zalo_name, 'status': record.status}
            })
        
        result = super(Zalo, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Zalo: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
