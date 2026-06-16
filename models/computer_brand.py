from odoo import models, fields, api


class ComputerBrand(models.Model):
    _name = 'sgt.computer.brand'
    _description = 'Computer Brand'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'name'

    name = fields.Char(string='Brand Name', required=True, help='Computer brand/manufacturer name (e.g., Dell, HP, Lenovo)')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')
    
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Brand name must be unique!')
    ]

    # ==================== LOGGING TRIGGERS ====================
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Computer Brand"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.computer.brand'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs
    
    def _log_activity(self, action_type, description=None, old_values=None, new_values=None):
        """Helper method to log activities"""
        try:
            self.env['sgt.activity.log'].log_activity(
                action_type=action_type,
                model_name=self._name,
                record_id=self.id,
                record_name=self.name,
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
        """Override create to log record creation"""
        records = super(ComputerBrand, self).create(vals_list)
        
        for record, vals in zip(records, vals_list):
            record._log_activity(
                action_type='create',
                description=f"Created Computer Brand: {record.name}",
                new_values=vals
            )
        
        return records

    def write(self, vals):
        """Override write to log record updates"""
        # Store old values before update
        old_values_list = []
        for record in self:
            old_values = {}
            for field in vals.keys():
                if hasattr(record, field):
                    old_values[field] = getattr(record, field)
            old_values_list.append(old_values)
        
        # Perform the actual update
        result = super(ComputerBrand, self).write(vals)
        
        # Log the changes
        for record, old_values in zip(self, old_values_list):
            record._log_activity(
                action_type='write',
                description=f"Updated Computer Brand: {record.name}",
                old_values=old_values,
                new_values=vals
            )
        
        return result

    def unlink(self):
        """Override unlink to log record deletion"""
        # Store values before deletion
        records_info = []
        for record in self:
            records_info.append({
                'name': record.name,
                'values': {'name': record.name}
            })
        
        # Perform deletion
        result = super(ComputerBrand, self).unlink()
        
        # Log deletion
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,  # Record no longer exists
                    record_name=record_info['name'],
                    description=f"Deleted Computer Brand: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        
        return result
