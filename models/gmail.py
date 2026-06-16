from odoo import models, fields, api


class Gmail(models.Model):
    _name = 'sgt.gmail'
    _description = 'Gmail Account'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'gmail_id'
    _rec_name = 'gmail_title'

    gmail_id = fields.Char(string='Gmail ID', required=True, help='Gmail address (e.g., example@gmail.com)')
    gmail_title = fields.Char(string='Gmail Title', compute='_compute_gmail_title', store=True)
    gmail_pass = fields.Char(string='Gmail Password')
    status = fields.Selection([
        ('active', 'Active'),
        ('cp', 'CP')
    ], string='Status', default='active')
    two_fa_chrome = fields.Char(string='2FA Chrome')
    mail_verify = fields.Char(string='Mail Verify', help='Verification email address')
    mail_verify_id = fields.Many2one('sgt.gmail', string='Mail Verify (Gmail)', help='Select from existing Gmail accounts')
    updated_date = fields.Date(string='Updated Date', default=fields.Date.today)
    updated_by = fields.Many2one('res.users', string='Updated By', default=lambda self: self.env.user)
    email_type = fields.Char(string='Email Type')
    chrome_number = fields.Selection([
        ('chrome1', 'Chrome 1'),
        ('chrome2', 'Chrome 2'),
        ('chrome3', 'Chrome 3'),
        ('chrome4', 'Chrome 4'),
        ('chrome5', 'Chrome 5')
    ], string='Chrome Number')
    color = fields.Selection([
        ('green', 'Xanh lá'),
        ('yellow', 'Vàng'),
        ('pink', 'Hồng'),
        ('black', 'Đen')
    ], string='Color')
    
    # Relationships - Gmail can be on multiple devices
    link_phone_ids = fields.Many2many('sgt.phone', 'gmail_phone_rel', 'gmail_id', 'phone_id',
                                      string='On Phones', help='Can login on multiple phones')
    link_hub_ids = fields.Many2many('sgt.hub.vm', 'gmail_hub_rel', 'gmail_id', 'hub_id',
                                    string='On HUBs', help='Can login on multiple HUBs')
    link_profile_ids = fields.Many2many('sgt.librewolf.profile', 'gmail_profile_rel', 'gmail_id', 'profile_id',
                                        string='On Profiles', help='Can login on multiple LibreWolf Profiles')
    link_server_pc_ids = fields.Many2many('sgt.server.pc', 'gmail_server_rel', 'gmail_id', 'server_id',
                                          string='On Server PCs', help='Can login directly on multiple Server PCs')
    
    # Location display - multiple locations
    location = fields.Text(string='Locations', compute='_compute_location', store=True,
                          help='Shows all locations where this Gmail account is logged in')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('gmail_id', 'gmail_pass')
    def _compute_gmail_title(self):
        for record in self:
            parts = []
            if record.gmail_id:
                parts.append(record.gmail_id)
            if record.gmail_pass:
                parts.append(record.gmail_pass)
            record.gmail_title = ' - '.join(parts) if parts else ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Gmail Account"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.gmail'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends('gmail_title', 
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
                if record.gmail_title:
                    parts.append(record.gmail_title)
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
                if record.gmail_title:
                    parts.append(record.gmail_title)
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
                if record.gmail_title:
                    parts.append(record.gmail_title)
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
                if record.gmail_title:
                    parts.append(record.gmail_title)
                if server.server_title:
                    parts.append(server.server_title)
                if parts:
                    locations.append(' → '.join(parts))
            
            record.location = '\n'.join(locations) if locations else ''

    @api.onchange('mail_verify_id')
    def _onchange_mail_verify_id(self):
        """Auto-fill mail_verify when selecting from Gmail"""
        if self.mail_verify_id:
            self.mail_verify = self.mail_verify_id.gmail_id

    def action_add_social_account(self):
        """Open wizard to add social media accounts linked to this Gmail"""
        return {
            'name': 'Add Social Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.social.account.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_gmail_id': self.id}
        }

    def action_unlink_gmail(self):
        """Unlink Gmail from phone with confirmation"""
        phone_id = self.env.context.get('active_id')
        phone_name = ""
        if phone_id:
            phone = self.env['sgt.phone'].browse(phone_id)
            phone_name = phone.phone_title if phone.exists() else ""
        
        return {
            'name': 'Xác nhận gỡ liên kết',
            'type': 'ir.actions.act_window',
            'res_model': 'confirm.unlink.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_message': f'Bạn có chắc chắn muốn gỡ liên kết Gmail "{self.gmail_title}" khỏi Phone "{phone_name}"?',
                'default_model_name': self._name,
                'default_record_id': self.id,
                'default_action_method': '_perform_unlink_gmail'
            }
        }

    def _perform_unlink_gmail(self):
        """Actual unlink operation without confirmation"""
        phone_id = self.env.context.get('active_id')
        if phone_id:
            phone = self.env['sgt.phone'].browse(phone_id)
            phone.write({'gmail_ids': [(3, self.id)]})
        return {'type': 'ir.actions.client', 'tag': 'reload'}
    # ==================== LOGGING TRIGGERS ====================
    
    def _log_activity(self, action_type, description=None, old_values=None, new_values=None):
        """Helper method to log activities"""
        try:
            self.env['sgt.activity.log'].log_activity(
                action_type=action_type,
                model_name=self._name,
                record_id=self.id,
                record_name=self.gmail_title or self.gmail_id,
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
        records = super(Gmail, self).create(vals_list)
        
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
                description=f"Created Gmail Account: {record.gmail_title or record.gmail_id}",
                new_values=vals
            )
            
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
                                    record_name=record.gmail_title or record.gmail_id,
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
        
        # Define Many2many relationship fields to track
        m2m_fields = {
            'link_phone_ids': ('sgt.phone', 'phone_title'),
            'link_hub_ids': ('sgt.hub.vm', 'hub_title'),
            'link_profile_ids': ('sgt.librewolf.profile', 'profile_title'),
            'link_server_pc_ids': ('sgt.server.pc', 'server_title'),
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
        
        # Perform the actual update
        result = super(Gmail, self).write(vals)
        
        # Log the changes
        for record, old_values, old_m2m in zip(self, old_values_list, old_relationships):
            # Log regular field updates
            record._log_activity(
                action_type='write',
                description=f"Updated Gmail Account: {record.gmail_title or record.gmail_id}",
                old_values=old_values,
                new_values=vals
            )
            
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
                                    record_name=record.gmail_title or record.gmail_id,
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
                                    record_name=record.gmail_title or record.gmail_id,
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
        # Store values before deletion
        records_info = []
        for record in self:
            records_info.append({
                'name': record.gmail_title or record.gmail_id,
                'values': {
                    'gmail_id': record.gmail_id,
                    'status': record.status,
                    'email_type': record.email_type
                }
            })
        
        # Perform deletion
        result = super(Gmail, self).unlink()
        
        # Log deletion
        for record_info in records_info:
            self.env['sgt.activity.log'].log_activity(
                action_type='unlink',
                model_name=self._name,
                record_id=0,  # Record no longer exists
                record_name=record_info['name'],
                description=f"Deleted Gmail Account: {record_info['name']}",
                old_values=record_info['values']
            )
        
        return result