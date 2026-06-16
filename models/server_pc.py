from odoo import models, fields, api
from odoo.exceptions import UserError


class ServerPC(models.Model):
    _name = 'sgt.server.pc'
    _description = 'Server PC'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'name'
    _rec_name = 'server_title'

    server_id = fields.Char(string='Server ID', help='Custom ID like SRV001, PC001')
    name = fields.Char(string='Name', required=True)
    server_title = fields.Char(string='Server Title', compute='_compute_server_title', store=True)
    type = fields.Selection([
        ('server', 'Server'),
        ('pc', 'PC')
    ], string='Type', default='server')
    status = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], string='Status', default='active')
    brand_id = fields.Many2one('sgt.computer.brand', string='Brand', help='Computer brand/manufacturer')
    project = fields.Text(string='Project', help='Project information')
    placement = fields.Char(string='Placement')
    describe = fields.Text(string='Description')
    remote_desktop = fields.Char(string='Remote Desktop')
    anydesk_pass = fields.Char(string='AnyDesk + Pass')
    notes = fields.Text(string='Notes')
    updated_by = fields.Many2one('res.users', string='Updated By', default=lambda self: self.env.user)
    updated_date = fields.Date(string='Updated Date', default=fields.Date.today)
    
    # Relationships
    disk_ids = fields.One2many('sgt.disk', 'server_pc_id', string='Disks')
    disk_count = fields.Integer(string='Disk Count', compute='_compute_disk_count')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')
    
    # LibreWolf Profiles and Gmail
    librewolf_profile_ids = fields.One2many('sgt.librewolf.profile', 'server_pc_id', string='LibreWolf Profiles')
    gmail_ids = fields.Many2many('sgt.gmail', 'gmail_server_rel', 'server_id', 'gmail_id',
                                 string='Gmail Accounts')
    
    # Social Media Accounts
    facebook_ids = fields.Many2many('sgt.facebook', 'facebook_server_rel', 'server_id', 'facebook_id',
                                    string='Facebook Accounts')
    instagram_ids = fields.Many2many('sgt.instagram', 'instagram_server_rel', 'server_id', 'instagram_id',
                                     string='Instagram Accounts')
    thread_ids = fields.Many2many('sgt.thread', 'thread_server_rel', 'server_id', 'thread_id',
                                  string='Thread Accounts')
    linkedin_ids = fields.Many2many('sgt.linkedin', 'linkedin_server_rel', 'server_id', 'linkedin_id',
                                    string='LinkedIn Accounts')
    tiktok_ids = fields.Many2many('sgt.tiktok', 'tiktok_server_rel', 'server_id', 'tiktok_id',
                                  string='TikTok Accounts')
    twitter_ids = fields.Many2many('sgt.twitter', 'twitter_server_rel', 'server_id', 'twitter_id',
                                   string='Twitter Accounts')
    youtube_ids = fields.Many2many('sgt.youtube', 'youtube_server_rel', 'server_id', 'youtube_id',
                                   string='Youtube Accounts')
    shopee_ids = fields.Many2many('sgt.shopee', 'shopee_server_rel', 'server_id', 'shopee_id',
                                  string='Shopee Accounts')
    viber_ids = fields.Many2many('sgt.viber', 'viber_server_rel', 'server_id', 'viber_id',
                                 string='Viber Accounts')
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'whatsapp_server_rel', 'server_id', 'whatsapp_id',
                                    string='WhatsApp Accounts')
    fanpage_ids = fields.Many2many('sgt.fanpage', 'fanpage_server_rel', 'server_id', 'fanpage_id',
                                   string='Fanpage Accounts')
    group_fb_ids = fields.Many2many('sgt.group.fb', 'group_fb_server_rel', 'server_id', 'group_fb_id',
                                    string='Group FB Accounts')

    @api.depends('server_id', 'name', 'type')
    def _compute_server_title(self):
        for record in self:
            parts = []
            if record.server_id:
                parts.append(record.server_id)
            if record.name:
                parts.append(record.name)
            if record.type:
                type_label = dict(self._fields['type'].selection).get(record.type, '')
                parts.append(f"({type_label})")
            record.server_title = ' - '.join(parts) if parts else ''

    @api.depends('disk_ids')
    def _compute_disk_count(self):
        for record in self:
            record.disk_count = len(record.disk_ids)
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this server PC"""
        for record in self:
            # Find all logs where model_name = 'sgt.server.pc' and record_id = this record's id
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.server.pc'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    def action_add_disk(self):
        """Open wizard to add disks to this server PC"""
        return {
            'name': 'Add Disks',
            'type': 'ir.actions.act_window',
            'res_model': 'add.disk.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_librewolf_profile(self):
        """Open wizard to add LibreWolf profile to this Server PC"""
        return {
            'name': 'Add LibreWolf Profile',
            'type': 'ir.actions.act_window',
            'res_model': 'add.librewolf.profile.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_gmail(self):
        """Open wizard to add Gmail accounts to this Server PC"""
        return {
            'name': 'Add Gmail Accounts',
            'type': 'ir.actions.act_window',
            'res_model': 'add.gmail.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_facebook(self):
        """Open wizard to add Facebook accounts to this Server PC"""
        return {
            'name': 'Add Facebook Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.facebook.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_instagram(self):
        """Open wizard to add Instagram accounts to this Server PC"""
        return {
            'name': 'Add Instagram Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.instagram.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_thread(self):
        """Open wizard to add Thread accounts to this Server PC"""
        return {
            'name': 'Add Thread Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.thread.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_linkedin(self):
        """Open wizard to add LinkedIn accounts to this Server PC"""
        return {
            'name': 'Add LinkedIn Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.linkedin.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_tiktok(self):
        """Open wizard to add TikTok accounts to this Server PC"""
        return {
            'name': 'Add TikTok Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.tiktok.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_twitter(self):
        """Open wizard to add Twitter accounts to this Server PC"""
        return {
            'name': 'Add Twitter/X Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.twitter.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_youtube(self):
        """Open wizard to add Youtube accounts to this Server PC"""
        return {
            'name': 'Add Youtube Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.youtube.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_shopee(self):
        """Open wizard to add Shopee accounts to this Server PC"""
        return {
            'name': 'Add Shopee Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.shopee.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_viber(self):
        """Open wizard to add Viber accounts to this Server PC"""
        return {
            'name': 'Add Viber Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.viber.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_whatsapp(self):
        """Open wizard to add WhatsApp accounts to this Server PC"""
        return {
            'name': 'Add WhatsApp Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.whatsapp.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_fanpage(self):
        """Open wizard to add Fanpage to this Server PC"""
        return {
            'name': 'Add Fanpage',
            'type': 'ir.actions.act_window',
            'res_model': 'add.fanpage.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    def action_add_group_fb(self):
        """Open wizard to add Group FB to this Server PC"""
        return {
            'name': 'Add Group FB',
            'type': 'ir.actions.act_window',
            'res_model': 'add.group.fb.to.server.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_server_pc_id': self.id}
        }

    # ==================== LOGGING TRIGGERS ====================
    
    def _log_activity(self, action_type, description=None, old_values=None, new_values=None):
        """Helper method to log activities"""
        try:
            self.env['sgt.activity.log'].log_activity(
                action_type=action_type,
                model_name=self._name,
                record_id=self.id,
                record_name=self.server_title or self.name,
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
        records = super(ServerPC, self).create(vals_list)
        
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
                    record_name=record.server_title or record.name,
                    description=f"Created Server PC: {record.server_title or record.name}",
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
                                    record_name=record.server_title or record.name,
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
        result = super(ServerPC, self).write(vals)
        
        # Log the changes
        for record, old_values, old_m2m in zip(self, old_values_list, old_relationships):
            # Log regular field updates
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.server_title or record.name,
                    description=f"Updated Server PC: {record.server_title or record.name}",
                    old_values=old_values,
                    new_values=vals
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
                                    record_name=record.server_title or record.name,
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
                                    record_name=record.server_title or record.name,
                                    description=f"Unlinked from {model_name.split('.')[-1].replace('_', ' ').title()}: {getattr(related_record, title_field, '')}",
                                    relation_model=model_name,
                                    relation_record_id=removed_id,
                                    relation_record_name=getattr(related_record, title_field, '')
                                )
                        except:
                            pass
            
            # Log brand_id changes (Many2one)
            if 'brand_id' in vals and 'brand_id' in old_values:
                old_brand = old_values['brand_id']
                new_brand = record.brand_id
                
                # If brand changed (not just set/unset)
                if old_brand and new_brand and old_brand.id != new_brand.id:
                    try:
                        self.env['sgt.activity.log'].log_activity(
                            action_type='write',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.server_title or record.name,
                            description=f"Changed Brand from '{old_brand.name}' to '{new_brand.name}'",
                            relation_model='sgt.computer.brand',
                            relation_record_id=new_brand.id,
                            relation_record_name=new_brand.name
                        )
                    except:
                        pass
                # If brand was set (from empty)
                elif not old_brand and new_brand:
                    try:
                        self.env['sgt.activity.log'].log_activity(
                            action_type='link',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.server_title or record.name,
                            description=f"Linked to Brand: {new_brand.name}",
                            relation_model='sgt.computer.brand',
                            relation_record_id=new_brand.id,
                            relation_record_name=new_brand.name
                        )
                    except:
                        pass
                # If brand was removed
                elif old_brand and not new_brand:
                    try:
                        self.env['sgt.activity.log'].log_activity(
                            action_type='unlink_relation',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.server_title or record.name,
                            description=f"Unlinked from Brand: {old_brand.name}",
                            relation_model='sgt.computer.brand',
                            relation_record_id=old_brand.id,
                            relation_record_name=old_brand.name
                        )
                    except:
                        pass
        
        return result

    def unlink(self):
        """Override unlink with logging"""
        # Store values before deletion for logging
        records_info = []
        for record in self:
            records_info.append({
                'name': record.server_title or record.name,
                'values': {
                    'name': record.name,
                    'server_id': record.server_id,
                    'type': record.type,
                    'status': record.status
                }
            })
        
        # Perform deletion
        result = super(ServerPC, self).unlink()
        
        # Log deletion
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,  # Record no longer exists
                    record_name=record_info['name'],
                    description=f"Deleted Server PC: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        
        return result
    
    def action_delete_with_confirmation(self):
        """Action to delete with confirmation - called from button"""
        if len(self) == 1:
            message = f"<p><strong>Bạn có chắc chắn muốn xóa Server PC này không?</strong></p>"
            message += f"<p><strong>Tên:</strong> {self.server_title or self.name}</p>"
            if self.disk_count > 0:
                message += f"<p><strong>⚠️ Cảnh báo:</strong> Server PC này có {self.disk_count} disk(s) được liên kết.</p>"
            if self.librewolf_profile_ids:
                message += f"<p><strong>⚠️ Cảnh báo:</strong> Server PC này có {len(self.librewolf_profile_ids)} LibreWolf Profile(s) được liên kết.</p>"
            message += "<p><strong>Việc xóa sẽ không thể hoàn tác!</strong></p>"
        else:
            message = f"<p><strong>Bạn có chắc chắn muốn xóa {len(self)} Server PC(s) này không?</strong></p>"
            message += "<p><strong>Việc xóa sẽ không thể hoàn tác!</strong></p>"
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Xác nhận xóa Server PC',
            'res_model': 'confirm.delete.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_message': message,
                'default_model_name': self._name,
                'default_record_ids': ','.join(str(id) for id in self.ids)
            }
        }