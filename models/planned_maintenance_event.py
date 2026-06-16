from odoo import models, fields, api


class PlannedMaintenanceEvent(models.Model):
    _name = 'sgt.planned.maintenance.event'
    _description = 'Planned Maintenance Event (Calendar Only)'
    _rec_name = 'display_name'

    entity_model = fields.Char(string='Entity Model', required=True, index=True)
    entity_id = fields.Integer(string='Entity ID', required=True, index=True)
    entity_name = fields.Char(string='Entity Name', required=True)
    planned_date = fields.Date(string='Planned Date', required=True, index=True)
    display_name = fields.Char(string='Display Name', compute='_compute_display_name', store=True)
    color = fields.Integer(string='Color', default=3)  # Blue color for planned events

    @api.depends('entity_name', 'planned_date')
    def _compute_display_name(self):
        """Compute display name for calendar"""
        for record in self:
            record.display_name = f"[Planned] {record.entity_name}"

    @api.model
    def _generate_planned_events(self):
        """Generate planned maintenance events for calendar display
        This runs daily to update the calendar with upcoming maintenance dates"""
        
        # Delete old planned events (older than today)
        old_events = self.search([('planned_date', '<', fields.Date.today())])
        old_events.unlink()
        
        # Get all entity types with maintenance enabled
        configs = self.env['sgt.maintenance.config'].search([
            ('maintenance_enabled', '=', True),
            ('maintenance_interval_days', '>', 0)
        ])
        
        for config in configs:
            entity_model = config.entity_type
            
            try:
                model = self.env[entity_model]
                
                if not hasattr(model, 'maintenance_enabled'):
                    continue
                
                # Find entities with maintenance enabled and next_maintenance_date set
                entities = model.search([
                    ('maintenance_enabled', '=', True),
                    ('next_maintenance_date', '!=', False),
                    ('next_maintenance_date', '>=', fields.Date.today())
                ])
                
                for entity in entities:
                    # Check if planned event already exists
                    existing = self.search([
                        ('entity_model', '=', entity_model),
                        ('entity_id', '=', entity.id),
                        ('planned_date', '=', entity.next_maintenance_date)
                    ], limit=1)
                    
                    if not existing:
                        # Create planned event
                        self.create({
                            'entity_model': entity_model,
                            'entity_id': entity.id,
                            'entity_name': entity.display_name,
                            'planned_date': entity.next_maintenance_date,
                            'color': 3  # Blue for planned
                        })
                        
            except Exception as e:
                continue
        
        return True
