from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MaintenanceConfig(models.Model):
    _name = 'sgt.maintenance.config'
    _description = 'Maintenance Configuration by Entity Type'
    _order = 'sequence, entity_type'
    _sql_constraints = [
        ('entity_type_unique', 'UNIQUE(entity_type)', 'Entity type must be unique!')
    ]

    sequence = fields.Integer(string='Sequence', default=10)
    
    entity_type = fields.Selection([
        ('sgt.server.pc', 'Server PC'),
        ('sgt.laptop.pc', 'Laptop PC'),
        ('sgt.phone', 'Phone'),
        ('sgt.disk', 'Disk'),
        ('sgt.hub.vm', 'HUB VM'),
        ('sgt.librewolf.profile', 'LibreWolf Profile'),
        ('sgt.computer.brand', 'Computer Brand'),
        ('sgt.sdt', 'Phone Number (SDT)'),
        ('sgt.gmail', 'Gmail'),
        ('sgt.facebook', 'Facebook'),
        ('sgt.instagram', 'Instagram'),
        ('sgt.thread', 'Thread'),
        ('sgt.linkedin', 'LinkedIn'),
        ('sgt.fanpage', 'Fanpage'),
        ('sgt.group.fb', 'Group FB'),
        ('sgt.shopee', 'Shopee'),
        ('sgt.tiktok', 'TikTok'),
        ('sgt.twitter', 'Twitter (X)'),
        ('sgt.viber', 'Viber'),
        ('sgt.whatsapp', 'WhatsApp'),
        ('sgt.youtube', 'Youtube'),
        ('sgt.zalo', 'Zalo'),
    ], string='Entity Type', required=True)
    
    maintenance_enabled = fields.Boolean(
        string='Active',
        default=False,
        help='Enable/Disable maintenance for this entity type'
    )
    
    # Multiple interval fields for flexible combinations
    interval_years = fields.Integer(
        string='Years',
        default=0,
        help='Number of years'
    )
    
    interval_months = fields.Integer(
        string='Months',
        default=1,
        help='Number of months'
    )
    
    interval_weeks = fields.Integer(
        string='Weeks',
        default=0,
        help='Number of weeks'
    )
    
    interval_days = fields.Integer(
        string='Days',
        default=0,
        help='Number of days'
    )
    
    maintenance_interval_days = fields.Integer(
        string='Total Days',
        compute='_compute_maintenance_interval_days',
        store=True,
        help='Total maintenance interval in days (auto-calculated)'
    )

    @api.depends('interval_years', 'interval_months', 'interval_weeks', 'interval_days')
    def _compute_maintenance_interval_days(self):
        """Calculate total days from years + months + weeks + days"""
        for record in self:
            total = 0
            total += record.interval_years * 365
            total += record.interval_months * 30
            total += record.interval_weeks * 7
            total += record.interval_days
            # Don't auto-reset to 30 if total is 0 - keep the actual value
            record.maintenance_interval_days = total

    @api.constrains('maintenance_enabled', 'maintenance_interval_days')
    def _check_interval_when_enabled(self):
        """Validate that interval > 0 when maintenance is enabled"""
        for record in self:
            if record.maintenance_enabled and record.maintenance_interval_days <= 0:
                raise ValidationError(
                    _('Maintenance interval must be greater than 0 when maintenance is enabled.\n'
                      'Please set Years, Months, Weeks, or Days.')
                )

    def write(self, vals):
        """Override write to auto-update entities when Active is toggled or interval changes"""
        result = super(MaintenanceConfig, self).write(vals)
        
        # Check if maintenance_enabled was toggled ON or interval changed
        maintenance_toggled_on = 'maintenance_enabled' in vals and vals.get('maintenance_enabled')
        maintenance_toggled_off = 'maintenance_enabled' in vals and not vals.get('maintenance_enabled')
        interval_changed = any(key in vals for key in ['interval_years', 'interval_months', 'interval_weeks', 'interval_days'])
        
        if maintenance_toggled_on or interval_changed:
            for record in self:
                if record.maintenance_enabled and record.maintenance_interval_days > 0:
                    # Auto-update ALL entities of this type
                    self._auto_update_entities(record.entity_type, record.maintenance_interval_days)
        
        # Khi UNACTIVE, xóa tất cả planned requests của entity type này
        if maintenance_toggled_off:
            for record in self:
                try:
                    planned_requests = self.env['sgt.maintenance.request'].search([
                        ('entity_model', '=', record.entity_type),
                        ('is_planned', '=', True)
                    ])
                    if planned_requests:
                        planned_requests.unlink()
                        import logging
                        _logger = logging.getLogger(__name__)
                        _logger.info(f"Deleted {len(planned_requests)} planned requests for {record.entity_type}")
                except:
                    pass
        
        return result
    
    def _auto_update_entities(self, entity_type, interval_days):
        """Auto-update maintenance fields for all entities of given type"""
        try:
            # Use SQL for better performance and to avoid triggering computed fields
            from datetime import date, timedelta
            
            # Get table name from model
            model = self.env[entity_type]
            table_name = model._table
            
            # Calculate next_maintenance_date = today + interval
            next_date = date.today() + timedelta(days=interval_days)
            
            # Update ALL entities (overwrite existing data)
            # Set maintenance_enabled=TRUE, maintenance_interval_days, and next_maintenance_date
            self.env.cr.execute(f"""
                UPDATE {table_name}
                SET 
                    maintenance_enabled = TRUE,
                    maintenance_interval_days = %s,
                    next_maintenance_date = %s
            """, (interval_days, next_date))
            
            # Log the update
            count = self.env.cr.rowcount
            import logging
            _logger = logging.getLogger(__name__)
            _logger.info(f"Auto-updated {count} {entity_type} entities with interval={interval_days} days, next_date={next_date}")
            
        except Exception as e:
            import logging
            _logger = logging.getLogger(__name__)
            _logger.error(f"Failed to auto-update entities for {entity_type}: {e}")

    @api.model
    def _init_default_configs(self):
        """Initialize default configurations for all entity types (called automatically)"""
        entity_types = [
            ('sgt.server.pc', 10, 'Server PC'),
            ('sgt.laptop.pc', 20, 'Laptop PC'),
            ('sgt.phone', 30, 'Phone'),
            ('sgt.disk', 40, 'Disk'),
            ('sgt.hub.vm', 50, 'HUB VM'),
            ('sgt.librewolf.profile', 60, 'LibreWolf Profile'),
            ('sgt.computer.brand', 70, 'Computer Brand'),
            ('sgt.sdt', 80, 'Phone Number (SDT)'),
            ('sgt.gmail', 90, 'Gmail'),
            ('sgt.facebook', 100, 'Facebook'),
            ('sgt.instagram', 110, 'Instagram'),
            ('sgt.thread', 120, 'Thread'),
            ('sgt.linkedin', 130, 'LinkedIn'),
            ('sgt.fanpage', 140, 'Fanpage'),
            ('sgt.group.fb', 150, 'Group FB'),
            ('sgt.shopee', 160, 'Shopee'),
            ('sgt.tiktok', 170, 'TikTok'),
            ('sgt.twitter', 180, 'Twitter (X)'),
            ('sgt.viber', 190, 'Viber'),
            ('sgt.whatsapp', 200, 'WhatsApp'),
            ('sgt.youtube', 210, 'Youtube'),
            ('sgt.zalo', 220, 'Zalo'),
        ]
        
        for entity_type, sequence, name in entity_types:
            # Use SQL to check existence to avoid triggering computed fields
            self.env.cr.execute("""
                SELECT id FROM sgt_maintenance_config 
                WHERE entity_type = %s
                LIMIT 1
            """, (entity_type,))
            
            if not self.env.cr.fetchone():
                # Create only if doesn't exist
                try:
                    self.create({
                        'entity_type': entity_type,
                        'sequence': sequence,
                        'maintenance_enabled': False,
                        'interval_months': 1,
                        'interval_years': 0,
                        'interval_weeks': 0,
                        'interval_days': 0
                    })
                except Exception:
                    # Skip if already exists (race condition)
                    pass

    @api.model
    def init_default_configs(self):
        """Public method to initialize configs (for backward compatibility)"""
        return self._init_default_configs()

    @api.model
    def _register_hook(self):
        """Called after module installation/upgrade to initialize configs"""
        super(MaintenanceConfig, self)._register_hook()
        # Initialize default configs if not exist
        self._init_default_configs()