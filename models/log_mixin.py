from odoo import models, fields, api
import json


class LogMixin(models.AbstractModel):
    _name = 'sgt.log.mixin'
    _description = 'Logging Mixin for SGT Models'

    # Fields to exclude from logging (system fields)
    _log_exclude_fields = [
        'id', 'create_date', 'create_uid', 'write_date', 'write_uid', 
        '__last_update', 'display_name'
    ]

    def _get_log_name(self):
        """Get display name for logging"""
        if hasattr(self, '_rec_name') and self._rec_name:
            return getattr(self, self._rec_name, '') or f"ID: {self.id}"
        return getattr(self, 'name', '') or f"ID: {self.id}"

    def _get_activity_log_model(self):
        """Get activity log model with lazy loading to avoid circular dependency"""
        import logging
        _logger = logging.getLogger(__name__)
        try:
            activity_log = self.env['sgt.activity.log']
            _logger.info(f"Successfully got activity log model: {activity_log}")
            return activity_log
        except Exception as e:
            _logger.error(f"Failed to get activity log model: {e}")
            raise

    def _get_location_info(self):
        """Get location information for the record"""
        location_info = []
        
        # Check for common location fields
        if hasattr(self, 'location') and self.location:
            return self.location
            
        # Build location from relationships
        if hasattr(self, 'server_pc_id') and self.server_pc_id:
            location_info.append(f"Server: {self.server_pc_id.server_title}")
        if hasattr(self, 'hub_vm_id') and self.hub_vm_id:
            location_info.append(f"HUB: {self.hub_vm_id.hub_title}")
        if hasattr(self, 'disk_id') and self.disk_id:
            location_info.append(f"Disk: {self.disk_id.disk_title}")
        if hasattr(self, 'phone_id') and self.phone_id:
            location_info.append(f"Phone: {self.phone_id.phone_title}")
            
        return ' → '.join(location_info) if location_info else 'Unknown Location'

    def _prepare_log_values(self, values):
        """Prepare values for logging (exclude system fields and format)"""
        log_values = {}
        for field, value in values.items():
            if field not in self._log_exclude_fields:
                # Handle Many2one fields
                if isinstance(value, tuple) and len(value) == 2:
                    log_values[field] = f"{value[1]} (ID: {value[0]})"
                # Handle Many2many fields
                elif isinstance(value, list) and value and isinstance(value[0], tuple):
                    if value[0][0] == 6:  # Replace operation
                        record_names = []
                        for record_id in value[0][2]:
                            try:
                                field_obj = self._fields.get(field)
                                if field_obj and hasattr(field_obj, 'comodel_name'):
                                    record = self.env[field_obj.comodel_name].browse(record_id)
                                    record_names.append(record.display_name or f"ID: {record_id}")
                            except:
                                record_names.append(f"ID: {record_id}")
                        log_values[field] = record_names
                    else:
                        log_values[field] = str(value)
                else:
                    log_values[field] = value
        return log_values

    def _log_field_changes(self, old_values, new_values):
        """Log specific field changes"""
        changes = []
        all_fields = set(old_values.keys()) | set(new_values.keys())
        
        for field in all_fields:
            old_val = old_values.get(field, 'Not Set')
            new_val = new_values.get(field, 'Not Set')
            
            if old_val != new_val:
                field_label = self._fields.get(field, type('obj', (object,), {'string': field})).string
                changes.append(f"{field_label}: '{old_val}' → '{new_val}'")
        
        return '\n'.join(changes)

    def _log_many2many_changes(self, field_name, old_ids, new_ids):
        """Log Many2many field changes"""
        if not hasattr(self, field_name):
            return
            
        field_obj = self._fields.get(field_name)
        if not field_obj or not hasattr(field_obj, 'comodel_name'):
            return
            
        comodel = self.env[field_obj.comodel_name]
        
        # Find added and removed records
        added_ids = set(new_ids) - set(old_ids)
        removed_ids = set(old_ids) - set(new_ids)
        
        # Log additions
        for record_id in added_ids:
            try:
                related_record = comodel.browse(record_id)
                self._get_activity_log_model().log_relation_change(
                    action_type='link',
                    model_name=self._name,
                    record_id=self.id,
                    record_name=self._get_log_name(),
                    relation_model=field_obj.comodel_name,
                    relation_record_id=record_id,
                    relation_record_name=related_record.display_name or f"ID: {record_id}",
                    description=f"Linked to {field_obj.string}: {related_record.display_name}"
                )
            except:
                pass
        
        # Log removals
        for record_id in removed_ids:
            try:
                related_record = comodel.browse(record_id)
                self._get_activity_log_model().log_relation_change(
                    action_type='unlink_relation',
                    model_name=self._name,
                    record_id=self.id,
                    record_name=self._get_log_name(),
                    relation_model=field_obj.comodel_name,
                    relation_record_id=record_id,
                    relation_record_name=related_record.display_name or f"ID: {record_id}",
                    description=f"Unlinked from {field_obj.string}: {related_record.display_name}"
                )
            except:
                pass

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation"""
        records = super(LogMixin, self).create(vals_list)
        
        for record, vals in zip(records, vals_list):
            try:
                log_values = record._prepare_log_values(vals)
                self._get_activity_log_model().log_create(
                    model_name=record._name,
                    record_id=record.id,
                    record_name=record._get_log_name(),
                    values=log_values
                )
            except Exception as e:
                # Don't break the main operation if logging fails
                pass
        
        return records

    def write(self, vals):
        """Override write to log record updates"""
        # Debug logging
        import logging
        _logger = logging.getLogger(__name__)
        _logger.info(f"LogMixin.write called for {self._name} with vals: {vals}")
        
        # Store old values before update
        old_values_list = []
        old_many2many_values = {}
        
        for record in self:
            old_values = {}
            # Store current values
            for field in vals.keys():
                if field not in self._log_exclude_fields:
                    if hasattr(record, field):
                        current_value = getattr(record, field)
                        # Handle Many2one
                        if hasattr(current_value, 'id'):
                            old_values[field] = (current_value.id, current_value.display_name)
                        # Handle Many2many
                        elif hasattr(current_value, 'ids'):
                            old_many2many_values[field] = current_value.ids
                            old_values[field] = [r.display_name for r in current_value]
                        else:
                            old_values[field] = current_value
            old_values_list.append(old_values)
        
        # Perform the actual update
        result = super(LogMixin, self).write(vals)
        
        # Log the changes
        for record, old_values in zip(self, old_values_list):
            try:
                new_values = record._prepare_log_values(vals)
                old_log_values = record._prepare_log_values(old_values)
                
                # Log general update
                changes_description = record._log_field_changes(old_log_values, new_values)
                if changes_description:
                    _logger.info(f"Logging changes for {record._name} ID {record.id}: {changes_description}")
                    try:
                        log_result = self._get_activity_log_model().log_write(
                            model_name=record._name,
                            record_id=record.id,
                            record_name=record._get_log_name(),
                            old_values=old_log_values,
                            new_values=new_values
                        )
                        _logger.info(f"Log created successfully: {log_result}")
                    except Exception as log_error:
                        _logger.error(f"Failed to create log: {log_error}")
                        import traceback
                        _logger.error(traceback.format_exc())
                
                # Log Many2many changes
                for field_name in vals.keys():
                    if field_name in old_many2many_values:
                        current_ids = getattr(record, field_name).ids
                        record._log_many2many_changes(field_name, old_many2many_values[field_name], current_ids)
                
                # Log status changes specifically
                if 'status' in vals and 'status' in old_values:
                    old_status = old_values.get('status')
                    new_status = vals.get('status')
                    if old_status != new_status:
                        self._get_activity_log_model().log_status_change(
                            model_name=record._name,
                            record_id=record.id,
                            record_name=record._get_log_name(),
                            old_status=old_status,
                            new_status=new_status
                        )
                        
            except Exception as e:
                # Don't break the main operation if logging fails
                pass
        
        return result

    def unlink(self):
        """Override unlink to log record deletion"""
        # Store values before deletion
        records_info = []
        for record in self:
            try:
                record_info = {
                    'id': record.id,
                    'name': record._get_log_name(),
                    'location': record._get_location_info(),
                    'values': {}
                }
                
                # Store important field values
                for field_name, field in record._fields.items():
                    if field_name not in self._log_exclude_fields and hasattr(record, field_name):
                        try:
                            value = getattr(record, field_name)
                            if hasattr(value, 'display_name'):
                                record_info['values'][field_name] = value.display_name
                            elif hasattr(value, 'ids'):
                                record_info['values'][field_name] = [r.display_name for r in value]
                            else:
                                record_info['values'][field_name] = value
                        except:
                            pass
                
                records_info.append(record_info)
            except:
                pass
        
        # Perform deletion
        result = super(LogMixin, self).unlink()
        
        # Log deletion
        for record_info in records_info:
            try:
                self._get_activity_log_model().log_unlink(
                    model_name=self._name,
                    record_id=record_info['id'],
                    record_name=record_info['name'],
                    values=record_info['values']
                )
            except:
                pass
        
        return result