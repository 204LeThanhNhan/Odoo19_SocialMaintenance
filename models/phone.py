from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Phone(models.Model):
    _name = 'sgt.phone'
    _description = 'Phone (Physical or Virtual)'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'name'
    _rec_name = 'phone_title'

    phone_id = fields.Char(string='ID Phone', required=True)
    model_imei = fields.Char(string='Model + IMEI')
    name = fields.Char(string='Name', compute='_compute_name', store=True)
    phone_title = fields.Char(string='Phone Title', compute='_compute_phone_title', store=True)
    image_ids = fields.Many2many('ir.attachment', 'phone_image_rel', 'phone_id', 'attachment_id', 
                                  string='Images', help='Phone images')
    icloud_user = fields.Char(string='iCloud User')
    icloud_pass = fields.Char(string='iCloud Pass')
    on_part = fields.Char(string='On Part')
    on_department = fields.Char(string='On Department')
    is_virtual = fields.Boolean(string='Is Virtual Phone', default=False)
    
    # For virtual phones
    disk_id = fields.Many2one('sgt.disk', string='On Disk', help='For virtual phones only')
    location = fields.Char(string='Location', compute='_compute_location', store=True,
                           help='Shows Disk and Server PC location for virtual phones')
    
    # Relationships
    sdt_ids = fields.One2many('sgt.sdt', 'phone_id', string='Phone Numbers')
    gmail_ids = fields.Many2many('sgt.gmail', 'gmail_phone_rel', 'phone_id', 'gmail_id',
                                 string='Gmail Accounts')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')
    
    # Social Media Accounts
    facebook_ids = fields.Many2many('sgt.facebook', 'facebook_phone_rel', 'phone_id', 'facebook_id',
                                    string='Facebook Accounts')
    instagram_ids = fields.Many2many('sgt.instagram', 'instagram_phone_rel', 'phone_id', 'instagram_id',
                                     string='Instagram Accounts')
    thread_ids = fields.Many2many('sgt.thread', 'thread_phone_rel', 'phone_id', 'thread_id',
                                  string='Thread Accounts')
    linkedin_ids = fields.Many2many('sgt.linkedin', 'linkedin_phone_rel', 'phone_id', 'linkedin_id',
                                    string='LinkedIn Accounts')
    tiktok_ids = fields.Many2many('sgt.tiktok', 'tiktok_phone_rel', 'phone_id', 'tiktok_id',
                                  string='TikTok Accounts')
    twitter_ids = fields.Many2many('sgt.twitter', 'twitter_phone_rel', 'phone_id', 'twitter_id',
                                   string='Twitter Accounts')
    youtube_ids = fields.Many2many('sgt.youtube', 'youtube_phone_rel', 'phone_id', 'youtube_id',
                                   string='Youtube Accounts')
    shopee_ids = fields.Many2many('sgt.shopee', 'shopee_phone_rel', 'phone_id', 'shopee_id',
                                  string='Shopee Accounts')
    viber_ids = fields.Many2many('sgt.viber', 'viber_phone_rel', 'phone_id', 'viber_id',
                                 string='Viber Accounts')
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'whatsapp_phone_rel', 'phone_id', 'whatsapp_id',
                                    string='WhatsApp Accounts')
    fanpage_ids = fields.Many2many('sgt.fanpage', 'fanpage_phone_rel', 'phone_id', 'fanpage_id',
                                   string='Fanpage Accounts')
    group_fb_ids = fields.Many2many('sgt.group.fb', 'group_fb_phone_rel', 'phone_id', 'group_fb_id',
                                    string='Group FB Accounts')
    
    @api.depends('phone_id', 'model_imei')
    def _compute_name(self):
        for record in self:
            if record.phone_id and record.model_imei:
                record.name = f"{record.phone_id} - {record.model_imei}"
            elif record.phone_id:
                record.name = record.phone_id
            else:
                record.name = 'New Phone'
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this phone"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.phone'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends('phone_id', 'model_imei')
    def _compute_phone_title(self):
        for record in self:
            parts = []
            if record.phone_id:
                parts.append(record.phone_id)
            if record.model_imei:
                parts.append(record.model_imei)
            record.phone_title = ' - '.join(parts) if parts else ''

    @api.depends('phone_title', 'disk_id', 'disk_id.disk_title', 'disk_id.server_pc_id', 'disk_id.server_pc_id.server_title')
    def _compute_location(self):
        for record in self:
            if record.is_virtual and record.disk_id:
                parts = []
                if record.phone_title:
                    parts.append(record.phone_title)
                if record.disk_id.disk_title:
                    parts.append(record.disk_id.disk_title)
                if record.disk_id.server_pc_id and record.disk_id.server_pc_id.server_title:
                    parts.append(record.disk_id.server_pc_id.server_title)
                record.location = ' -> '.join(parts) if parts else ''
            else:
                record.location = ''

    @api.constrains('is_virtual', 'disk_id')
    def _check_virtual_phone_disk(self):
        for record in self:
            if record.is_virtual and not record.disk_id:
                raise ValidationError('Virtual Phone must be assigned to a Disk!')

    def action_unlink_disk(self):
        """Unlink virtual phone from disk without deleting the phone"""
        self.write({'disk_id': False})
        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def action_transfer_disk(self):
        """Open wizard to transfer phone to another disk"""
        return {
            'name': 'Transfer Phone to Another Disk',
            'type': 'ir.actions.act_window',
            'res_model': 'transfer.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_phone_id': self.id,
                'default_current_disk_id': self.disk_id.id if self.disk_id else False
            }
        }

    def action_add_sdt(self):
        """Open wizard to add phone numbers to this phone"""
        return {
            'name': 'Add Phone Numbers',
            'type': 'ir.actions.act_window',
            'res_model': 'add.sdt.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_gmail(self):
        """Open wizard to add gmail accounts to this phone"""
        return {
            'name': 'Add Gmail Accounts',
            'type': 'ir.actions.act_window',
            'res_model': 'add.gmail.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_facebook(self):
        """Open wizard to add Facebook accounts to this phone"""
        return {
            'name': 'Add Facebook Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.facebook.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_instagram(self):
        """Open wizard to add Instagram accounts to this phone"""
        return {
            'name': 'Add Instagram Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.instagram.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_thread(self):
        """Open wizard to add Thread accounts to this phone"""
        return {
            'name': 'Add Thread Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.thread.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_linkedin(self):
        """Open wizard to add LinkedIn accounts to this phone"""
        return {
            'name': 'Add LinkedIn Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.linkedin.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_tiktok(self):
        """Open wizard to add TikTok accounts to this phone"""
        return {
            'name': 'Add TikTok Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.tiktok.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_twitter(self):
        """Open wizard to add Twitter accounts to this phone"""
        return {
            'name': 'Add Twitter/X Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.twitter.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_youtube(self):
        """Open wizard to add Youtube accounts to this phone"""
        return {
            'name': 'Add Youtube Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.youtube.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_shopee(self):
        """Open wizard to add Shopee accounts to this phone"""
        return {
            'name': 'Add Shopee Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.shopee.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_viber(self):
        """Open wizard to add Viber accounts to this phone"""
        return {
            'name': 'Add Viber Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.viber.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_whatsapp(self):
        """Open wizard to add WhatsApp accounts to this phone"""
        return {
            'name': 'Add WhatsApp Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.whatsapp.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_fanpage(self):
        """Open wizard to add Fanpage to this phone"""
        return {
            'name': 'Add Fanpage',
            'type': 'ir.actions.act_window',
            'res_model': 'add.fanpage.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    def action_add_group_fb(self):
        """Open wizard to add Group FB to this phone"""
        return {
            'name': 'Add Group FB',
            'type': 'ir.actions.act_window',
            'res_model': 'add.group.fb.to.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_phone_id': self.id}
        }

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(Phone, self).create(vals_list)
        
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
                    record_name=record.phone_title,
                    description=f"Created Phone: {record.phone_title}",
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
                                    record_name=record.phone_title,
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
        result = super(Phone, self).write(vals)
        
        # Log the changes
        for record, old_values, old_m2m in zip(self, old_values_list, old_relationships):
            # Log regular field updates
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.phone_title,
                    description=f"Updated Phone: {record.phone_title}",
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
                                    record_name=record.phone_title,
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
                                    record_name=record.phone_title,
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
                'name': record.phone_title,
                'values': {'phone_id': record.phone_id, 'is_virtual': record.is_virtual}
            })
        
        result = super(Phone, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Phone: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
