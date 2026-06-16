from odoo import models, fields, api
from datetime import datetime, timedelta


class MaintenanceMixin(models.AbstractModel):
    _name = 'sgt.maintenance.mixin'
    _description = 'Maintenance Mixin for Entities'

    maintenance_enabled = fields.Boolean(
        string='Maintenance Enabled',
        default=False,
        help='Enable maintenance tracking for this entity'
    )
    
    last_maintenance_date = fields.Datetime(
        string='Last Maintenance',
        help='Date and time of last completed maintenance'
    )
    
    next_maintenance_date = fields.Date(
        string='Next Maintenance',
        compute='_compute_next_maintenance_date',
        store=True,
        help='Calculated next maintenance date based on interval'
    )
    
    maintenance_interval_days = fields.Integer(
        string='Maintenance Interval (Days)',
        compute='_compute_maintenance_interval_days',
        store=True,
        help='Maintenance interval in days from config'
    )
    
    maintenance_request_ids = fields.One2many(
        'sgt.maintenance.request',
        compute='_compute_maintenance_requests',
        string='Maintenance Requests'
    )
    
    maintenance_count = fields.Integer(
        string='Maintenance Count',
        compute='_compute_maintenance_count'
    )
    
    maintenance_total_cost = fields.Float(
        string='Total Maintenance Cost',
        compute='_compute_maintenance_total_cost'
    )

    @api.depends('maintenance_enabled')
    def _compute_maintenance_interval_days(self):
        """Get maintenance interval from config"""
        for record in self:
            if record.maintenance_enabled:
                config = self.env['sgt.maintenance.config'].search([
                    ('entity_type', '=', record._name)
                ], limit=1)
                if config:
                    record.maintenance_interval_days = config.maintenance_interval_days
                else:
                    record.maintenance_interval_days = 30  # Default 30 days
            else:
                record.maintenance_interval_days = 0

    @api.depends('last_maintenance_date', 'maintenance_interval_days', 'maintenance_enabled')
    def _compute_next_maintenance_date(self):
        """Calculate next maintenance date"""
        for record in self:
            if record.maintenance_enabled and record.maintenance_interval_days > 0:
                if record.last_maintenance_date:
                    # Convert datetime to date for calculation
                    last_date = record.last_maintenance_date.date() if isinstance(record.last_maintenance_date, datetime) else record.last_maintenance_date
                    record.next_maintenance_date = last_date + timedelta(
                        days=record.maintenance_interval_days
                    )
                else:
                    # If no last maintenance, schedule for today + interval
                    record.next_maintenance_date = fields.Date.today() + timedelta(
                        days=record.maintenance_interval_days
                    )
            else:
                record.next_maintenance_date = False

    def _compute_maintenance_requests(self):
        """Get all maintenance requests for this entity"""
        for record in self:
            # Map entity model to Many2many field name
            field_mapping = {
                'sgt.server.pc': 'server_pc_ids',
                'sgt.laptop.pc': 'laptop_pc_ids',
                'sgt.phone': 'phone_ids',
                'sgt.disk': 'disk_ids',
                'sgt.hub.vm': 'hub_vm_ids',
                'sgt.librewolf.profile': 'librewolf_profile_ids',
                'sgt.computer.brand': 'computer_brand_ids',
                'sgt.sdt': 'sdt_ids',
                'sgt.gmail': 'gmail_ids',
                'sgt.facebook': 'facebook_ids',
                'sgt.instagram': 'instagram_ids',
                'sgt.thread': 'thread_ids',
                'sgt.linkedin': 'linkedin_ids',
                'sgt.fanpage': 'fanpage_ids',
                'sgt.group.fb': 'group_fb_ids',
                'sgt.shopee': 'shopee_ids',
                'sgt.tiktok': 'tiktok_ids',
                'sgt.twitter': 'twitter_ids',
                'sgt.viber': 'viber_ids',
                'sgt.whatsapp': 'whatsapp_ids',
                'sgt.youtube': 'youtube_ids',
                'sgt.zalo': 'zalo_ids',
            }
            
            field_name = field_mapping.get(record._name)
            if field_name:
                # Search for requests that include this entity OR apply to all entities of this type
                requests = self.env['sgt.maintenance.request'].search([
                    ('entity_model', '=', record._name),
                    '|',
                    (field_name, 'in', [record.id]),  # Specific entity selected
                    (field_name, '=', False)  # No specific entities = applies to all
                ])
                record.maintenance_request_ids = requests
            else:
                record.maintenance_request_ids = False

    @api.depends('maintenance_request_ids')
    def _compute_maintenance_count(self):
        """Count maintenance requests"""
        for record in self:
            record.maintenance_count = len(record.maintenance_request_ids)

    @api.depends('maintenance_request_ids.cost', 'maintenance_request_ids.state')
    def _compute_maintenance_total_cost(self):
        """Calculate total maintenance cost (only done requests)"""
        for record in self:
            done_requests = record.maintenance_request_ids.filtered(lambda r: r.state == 'done')
            record.maintenance_total_cost = sum(done_requests.mapped('cost'))

    def action_view_maintenance_requests(self):
        """Smart button action to view maintenance requests"""
        self.ensure_one()
        return {
            'name': f'Maintenance Requests - {self.display_name}',
            'type': 'ir.actions.act_window',
            'res_model': 'sgt.maintenance.request',
            'view_mode': 'list,form,kanban,calendar',
            'domain': [('entity_model', '=', self._name), ('entity_id', '=', self.id)],
            'context': {
                'default_entity_model': self._name,
                'default_entity_id': self.id,
                'default_entity_name': self.display_name
            }
        }

    def action_create_maintenance_request(self):
        """Action to create a new maintenance request for this entity"""
        self.ensure_one()
        return {
            'name': f'New Maintenance Request - {self.display_name}',
            'type': 'ir.actions.act_window',
            'res_model': 'sgt.maintenance.request',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_entity_model': self._name,
                'default_entity_id': self.id,
                'default_entity_name': self.display_name,
                'default_scheduled_date': self.next_maintenance_date or fields.Date.today()
            }
        }
