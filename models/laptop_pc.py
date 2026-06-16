from odoo import models, fields, api


class LaptopPC(models.Model):
    _name = 'sgt.laptop.pc'
    _description = 'Laptop PC'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'name'

    name = fields.Char(string='Name', required=True)
    computed_key = fields.Char(string='Computed Key', compute='_compute_key', store=True)
    laptop_pc_id = fields.Char(string='ID Laptop PC')
    status = fields.Char(string='Status')
    serial = fields.Char(string='Serial Number')
    type_pc = fields.Char(string='Type PC')
    brand_id = fields.Many2one('sgt.computer.brand', string='Brand', help='Computer brand/manufacturer')
    project = fields.Text(string='Project', help='Project information')
    password = fields.Char(string='Password')
    note = fields.Text(string='Note')
    link_hr = fields.Many2one('hr.employee', string='Assigned To')
    on_part = fields.Char(string='On Part')
    on_department = fields.Char(string='On Department')
    supplier_warranty = fields.Char(string='Supplier + Warranty')
    price = fields.Float(string='Price')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('laptop_pc_id', 'name')
    def _compute_key(self):
        for record in self:
            if record.laptop_pc_id and record.name:
                record.computed_key = f"{record.laptop_pc_id} - {record.name}"
            elif record.name:
                record.computed_key = record.name
            else:
                record.computed_key = ''
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Laptop PC"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.laptop.pc'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        records = super(LaptopPC, self).create(vals_list)
        for record, vals in zip(records, vals_list):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='create',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.computed_key or record.name,
                    description=f"Created Laptop PC: {record.computed_key or record.name}",
                    new_values=vals
                )
            except:
                pass
        return records

    def write(self, vals):
        old_values_list = []
        old_many2one_fields = []
        
        # Define Many2one fields to track separately
        many2one_fields = {
            'link_hr': ('hr.employee', 'name', 'Assigned To'),
        }
        
        for record in self:
            old_values = {}
            for field in vals.keys():
                if hasattr(record, field):
                    old_values[field] = getattr(record, field)
            old_values_list.append(old_values)
            
            # Store old Many2one field values
            old_m2o = {}
            for field_name in many2one_fields.keys():
                if field_name in vals:
                    field_value = getattr(record, field_name)
                    old_m2o[field_name] = field_value.id if field_value else False
            old_many2one_fields.append(old_m2o)
        
        result = super(LaptopPC, self).write(vals)
        
        for record, old_values, old_m2o in zip(self, old_values_list, old_many2one_fields):
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.computed_key or record.name,
                    description=f"Updated Laptop PC: {record.computed_key or record.name}",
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
                                        record_name=record.computed_key or record.name,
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
                                        record_name=record.computed_key or record.name,
                                        description=f"Set {display_name}: {getattr(new_record, title_field, '')}",
                                        relation_model=model_name,
                                        relation_record_id=new_id,
                                        relation_record_name=getattr(new_record, title_field, '')
                                    )
                            except:
                                pass
            
            # Log brand_id changes (Many2one) - keeping old logic for backward compatibility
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
                            record_name=record.computed_key or record.name,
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
                            record_name=record.computed_key or record.name,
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
                            record_name=record.computed_key or record.name,
                            description=f"Unlinked from Brand: {old_brand.name}",
                            relation_model='sgt.computer.brand',
                            relation_record_id=old_brand.id,
                            relation_record_name=old_brand.name
                        )
                    except:
                        pass
        return result

    def unlink(self):
        records_info = []
        for record in self:
            records_info.append({
                'name': record.computed_key or record.name,
                'values': {'laptop_pc_id': record.laptop_pc_id, 'name': record.name}
            })
        
        result = super(LaptopPC, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Laptop PC: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
