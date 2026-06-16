from odoo import models, fields, api


class SDT(models.Model):
    _name = 'sgt.sdt'
    _description = 'Phone Number (SĐT)'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'phone_number'
    _rec_name = 'phone_title'

    phone_number = fields.Char(string='Phone Number', required=True)
    name = fields.Char(string='Name')
    phone_title = fields.Char(string='Phone Title', compute='_compute_phone_title', store=True)
    sdt_title = fields.Char(string='SĐT Title', compute='_compute_sdt_title', store=True)
    status = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], string='Status', default='active')
    subscription_type = fields.Char(string='Subscription Type')
    customer_code = fields.Char(string='Customer Code')
    subscription_fee = fields.Float(string='Subscription Fee')
    other_fee = fields.Float(string='Other Fee')
    data_4g = fields.Char(string='4G Data')
    call_139 = fields.Char(string='Call 139')
    note = fields.Text(string='Note')
    
    # Relationships
    phone_id = fields.Many2one('sgt.phone', string='On Phone')
    on_part = fields.Char(string='On Part')
    on_department = fields.Char(string='On Department')
    
    # Location display
    location = fields.Char(string='Location', compute='_compute_location', store=True,
                          help='Shows full hierarchy from Phone Number to Server PC')
    
    zalo_id = fields.One2many('sgt.zalo', 'sdt_id', string='Zalo Account')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('phone_number', 'name')
    def _compute_phone_title(self):
        for record in self:
            parts = []
            if record.phone_number:
                parts.append(record.phone_number)
            if record.name:
                parts.append(record.name)
            record.phone_title = ' - '.join(parts) if parts else ''

    @api.depends('phone_number', 'name')
    def _compute_sdt_title(self):
        for record in self:
            if record.phone_number and record.name:
                record.sdt_title = f"{record.phone_number} - {record.name}"
            elif record.phone_number:
                record.sdt_title = record.phone_number
            else:
                record.sdt_title = ''

    @api.depends('phone_number', 'name')
    def _compute_key(self):
        for record in self:
            record.computed_key = record.phone_title
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this Phone Number"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.sdt'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    @api.depends('phone_title', 'phone_id', 'phone_id.phone_title', 'phone_id.is_virtual', 
                 'phone_id.disk_id', 'phone_id.disk_id.disk_title', 
                 'phone_id.disk_id.server_pc_id', 'phone_id.disk_id.server_pc_id.server_title')
    def _compute_location(self):
        for record in self:
            parts = []
            if record.phone_title:
                parts.append(record.phone_title)
            
            if record.phone_id:
                if record.phone_id.phone_title:
                    parts.append(record.phone_id.phone_title)
                # If phone is virtual, show its disk and server hierarchy
                if record.phone_id.is_virtual and record.phone_id.disk_id:
                    if record.phone_id.disk_id.disk_title:
                        parts.append(record.phone_id.disk_id.disk_title)
                    if record.phone_id.disk_id.server_pc_id and record.phone_id.disk_id.server_pc_id.server_title:
                        parts.append(record.phone_id.disk_id.server_pc_id.server_title)
            
            record.location = ' -> '.join(parts) if parts else ''

    def action_unlink_phone(self):
        """Unlink phone number from phone with confirmation"""
        return {
            'name': 'Xác nhận gỡ liên kết',
            'type': 'ir.actions.act_window',
            'res_model': 'confirm.unlink.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_message': f'Bạn có chắc chắn muốn gỡ liên kết SĐT "{self.phone_title}" khỏi Phone "{self.phone_id.phone_title if self.phone_id else ""}"?',
                'default_model_name': self._name,
                'default_record_id': self.id,
                'default_action_method': '_perform_unlink_phone'
            }
        }

    def _perform_unlink_phone(self):
        """Actual unlink operation without confirmation"""
        self.write({'phone_id': False})
        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def action_add_zalo(self):
        """Open wizard to add Zalo account to this phone number"""
        return {
            'name': 'Add Zalo Account',
            'type': 'ir.actions.act_window',
            'res_model': 'add.zalo.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_sdt_id': self.id}
        }

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(SDT, self).create(vals_list)
        
        for record, vals in zip(records, vals_list):
            # Log creation
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='create',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.phone_title,
                    description=f"Created SĐT: {record.phone_title}",
                    new_values=vals
                )
            except:
                pass
            
            # Log initial Many2one relationship (phone_id) if set during creation
            if 'phone_id' in vals and vals['phone_id']:
                try:
                    phone = self.env['sgt.phone'].browse(vals['phone_id'])
                    if phone.exists():
                        self.env['sgt.activity.log'].log_activity(
                            action_type='link',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.phone_title,
                            description=f"Linked to Phone: {phone.phone_title}",
                            relation_model='sgt.phone',
                            relation_record_id=phone.id,
                            relation_record_name=phone.phone_title
                        )
                except:
                    pass
        
        return records

    def write(self, vals):
        """Override write to log record updates and relationship changes"""
        old_values_list = []
        old_phone_ids = []
        
        for record in self:
            old_values = {}
            for field in vals.keys():
                if hasattr(record, field):
                    old_values[field] = getattr(record, field)
            old_values_list.append(old_values)
            
            # Store old phone_id
            old_phone_ids.append(record.phone_id.id if record.phone_id else False)
        
        result = super(SDT, self).write(vals)
        
        for record, old_values, old_phone_id in zip(self, old_values_list, old_phone_ids):
            # Log regular field updates
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.phone_title,
                    description=f"Updated SĐT: {record.phone_title}",
                    old_values=old_values,
                    new_values=vals
                )
            except:
                pass
            
            # Log Many2one relationship changes (phone_id)
            if 'phone_id' in vals:
                new_phone_id = record.phone_id.id if record.phone_id else False
                
                # If phone changed (not just set to same value)
                if old_phone_id != new_phone_id:
                    # Log unlink from old phone
                    if old_phone_id:
                        try:
                            old_phone = self.env['sgt.phone'].browse(old_phone_id)
                            if old_phone.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='unlink_relation',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.phone_title,
                                    description=f"Unlinked from Phone: {old_phone.phone_title}",
                                    relation_model='sgt.phone',
                                    relation_record_id=old_phone_id,
                                    relation_record_name=old_phone.phone_title
                                )
                        except:
                            pass
                    
                    # Log link to new phone
                    if new_phone_id:
                        try:
                            new_phone = self.env['sgt.phone'].browse(new_phone_id)
                            if new_phone.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='link',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.phone_title,
                                    description=f"Linked to Phone: {new_phone.phone_title}",
                                    relation_model='sgt.phone',
                                    relation_record_id=new_phone_id,
                                    relation_record_name=new_phone.phone_title
                                )
                        except:
                            pass
        
        return result

    def unlink(self):
        records_info = []
        for record in self:
            records_info.append({
                'name': record.phone_title,
                'values': {'phone_number': record.phone_number, 'status': record.status}
            })
        
        result = super(SDT, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted SĐT: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
