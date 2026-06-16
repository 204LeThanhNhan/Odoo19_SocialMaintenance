from odoo import models, fields, api
import json


class ActivityLog(models.Model):
    _name = 'sgt.activity.log'
    _description = 'Activity Log for SGT Social Maintenance'
    _order = 'action_date desc'
    _rec_name = 'log_title'

    log_title = fields.Char(string='Log Title', compute='_compute_log_title', store=True)
    
    # Basic Info
    action_type = fields.Selection([
        ('create', 'Created'),
        ('write', 'Updated'),
        ('unlink', 'Deleted'),
        ('link', 'Linked'),
        ('unlink_relation', 'Unlinked'),
        ('transfer', 'Transferred'),
        ('status_change', 'Status Changed'),
    ], string='Action Type', required=True)
    
    # Entity Info
    model_name = fields.Char(string='Model', required=True)
    model_display_name = fields.Char(string='Entity Type')
    record_id = fields.Integer(string='Record ID')
    record_name = fields.Char(string='Record Name')
    
    # User & Time
    user_id = fields.Many2one('res.users', string='User', required=True, default=lambda self: self.env.user)
    action_date = fields.Datetime(string='Action Date', default=fields.Datetime.now, required=True)
    
    # Details
    description = fields.Text(string='Description')
    old_values = fields.Text(string='Old Values')
    new_values = fields.Text(string='New Values')
    
    # Relationship Changes
    relation_model = fields.Char(string='Related Model')
    relation_record_id = fields.Integer(string='Related Record ID')
    relation_record_name = fields.Char(string='Related Record Name')
    
    # Transfer specific
    source_location = fields.Char(string='From Location')
    target_location = fields.Char(string='To Location')
    
    # Additional context
    context_info = fields.Text(string='Context Info')
    ip_address = fields.Char(string='IP Address')

    @api.depends('action_type', 'model_display_name', 'record_name', 'user_id')
    def _compute_log_title(self):
        for record in self:
            action_label = dict(record._fields['action_type'].selection).get(record.action_type, '')
            parts = []
            if action_label:
                parts.append(action_label)
            if record.model_display_name:
                parts.append(record.model_display_name)
            if record.record_name:
                parts.append(f'"{record.record_name}"')
            if record.user_id:
                parts.append(f'by {record.user_id.name}')
            record.log_title = ' '.join(parts) if parts else 'Activity Log'

    @api.model
    def log_activity(self, action_type, model_name, record_id, record_name=None, 
                     description=None, old_values=None, new_values=None,
                     relation_model=None, relation_record_id=None, relation_record_name=None,
                     source_location=None, target_location=None, context_info=None):
        """
        Create activity log entry
        """
        # Get model display name
        model_display_name = self.env['ir.model'].search([('model', '=', model_name)], limit=1).name
        
        # Get IP address from request
        ip_address = None
        if hasattr(self.env, 'context') and 'request' in self.env.context:
            try:
                ip_address = self.env.context['request'].httprequest.environ.get('REMOTE_ADDR')
            except:
                pass
        
        # Convert values to JSON string if they are dicts
        if isinstance(old_values, dict):
            old_values = json.dumps(old_values, indent=2, ensure_ascii=False)
        if isinstance(new_values, dict):
            new_values = json.dumps(new_values, indent=2, ensure_ascii=False)
        if isinstance(context_info, dict):
            context_info = json.dumps(context_info, indent=2, ensure_ascii=False)
        
        return self.create({
            'action_type': action_type,
            'model_name': model_name,
            'model_display_name': model_display_name,
            'record_id': record_id,
            'record_name': record_name,
            'description': description,
            'old_values': old_values,
            'new_values': new_values,
            'relation_model': relation_model,
            'relation_record_id': relation_record_id,
            'relation_record_name': relation_record_name,
            'source_location': source_location,
            'target_location': target_location,
            'context_info': context_info,
            'ip_address': ip_address,
        })

    @api.model
    def log_create(self, model_name, record_id, record_name, values=None):
        """Log record creation"""
        description = f"Created new {self.env[model_name]._description or model_name}"
        return self.log_activity(
            action_type='create',
            model_name=model_name,
            record_id=record_id,
            record_name=record_name,
            description=description,
            new_values=values
        )

    @api.model
    def log_write(self, model_name, record_id, record_name, old_values, new_values):
        """Log record update"""
        description = f"Updated {self.env[model_name]._description or model_name}"
        return self.log_activity(
            action_type='write',
            model_name=model_name,
            record_id=record_id,
            record_name=record_name,
            description=description,
            old_values=old_values,
            new_values=new_values
        )

    @api.model
    def log_unlink(self, model_name, record_id, record_name, values=None):
        """Log record deletion"""
        description = f"Deleted {self.env[model_name]._description or model_name}"
        return self.log_activity(
            action_type='unlink',
            model_name=model_name,
            record_id=record_id,
            record_name=record_name,
            description=description,
            old_values=values
        )

    @api.model
    def log_relation_change(self, action_type, model_name, record_id, record_name,
                           relation_model, relation_record_id, relation_record_name,
                           description=None):
        """Log relationship changes (link/unlink)"""
        if not description:
            action_label = 'Linked to' if action_type == 'link' else 'Unlinked from'
            description = f"{action_label} {self.env[relation_model]._description or relation_model}"
        
        return self.log_activity(
            action_type=action_type,
            model_name=model_name,
            record_id=record_id,
            record_name=record_name,
            description=description,
            relation_model=relation_model,
            relation_record_id=relation_record_id,
            relation_record_name=relation_record_name
        )

    @api.model
    def log_transfer(self, model_name, record_id, record_name, source_location, target_location, description=None):
        """Log transfer operations"""
        if not description:
            description = f"Transferred from {source_location} to {target_location}"
        
        return self.log_activity(
            action_type='transfer',
            model_name=model_name,
            record_id=record_id,
            record_name=record_name,
            description=description,
            source_location=source_location,
            target_location=target_location
        )

    @api.model
    def log_status_change(self, model_name, record_id, record_name, old_status, new_status):
        """Log status changes"""
        description = f"Status changed from '{old_status}' to '{new_status}'"
        return self.log_activity(
            action_type='status_change',
            model_name=model_name,
            record_id=record_id,
            record_name=record_name,
            description=description,
            old_values=old_status,
            new_values=new_status
        )