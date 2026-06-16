from odoo import models, fields, api
from odoo.exceptions import UserError


class Disk(models.Model):
    _name = 'sgt.disk'
    _description = 'Disk Storage'
    _inherit = ['sgt.maintenance.mixin']
    _order = 'name'
    _rec_name = 'disk_title'

    disk_id = fields.Char(string='Disk ID', help='Custom ID like DISK001, DISK002')
    name = fields.Char(string='Name', required=True)
    disk_title = fields.Char(string='Disk Title', compute='_compute_disk_title', store=True)
    storage_type = fields.Selection([
        ('storage', 'Lưu trữ'),
        ('os', 'Hệ điều hành'),
        ('both', 'Lưu trữ + HĐH')
    ], string='Storage Type', default='storage')
    status = fields.Selection([
        ('active', 'Active'),
        ('waiting', 'Waiting')
    ], string='Status', default='active')
    disk_type = fields.Selection([
        ('hdd_35', 'HDD 3.5"'),
        ('hdd_25', 'HDD 2.5"'),
        ('ssd_25', 'SSD 2.5"')
    ], string='Disk Type')
    capacity = fields.Selection([
        ('120gb', '120GB'),
        ('240gb', '240GB'),
        ('256gb', '256GB'),
        ('480gb', '480GB'),
        ('500gb', '500GB'),
        ('512gb', '512GB'),
        ('1tb', '1TB'),
        ('2tb', '2TB'),
        ('4tb', '4TB'),
        ('8tb', '8TB')
    ], string='Capacity')
    notes = fields.Text(string='Notes')
    
    # Relationships
    server_pc_id = fields.Many2one('sgt.server.pc', string='Server PC', ondelete='set null')
    hub_vm_ids = fields.One2many('sgt.hub.vm', 'disk_id', string='HUB VMs')
    phone_virtual_ids = fields.One2many('sgt.phone', 'disk_id', string='Virtual Phones')
    
    hub_count = fields.Integer(string='HUB Count', compute='_compute_counts')
    phone_count = fields.Integer(string='Phone Count', compute='_compute_counts')
    
    # Activity Logs
    activity_log_ids = fields.One2many('sgt.activity.log', compute='_compute_activity_logs', string='Activity Logs')

    @api.depends('disk_id', 'name')
    def _compute_disk_title(self):
        for record in self:
            parts = []
            if record.disk_id:
                parts.append(record.disk_id)
            if record.name:
                parts.append(record.name)
            record.disk_title = ' - '.join(parts) if parts else ''

    @api.depends('hub_vm_ids', 'phone_virtual_ids')
    def _compute_counts(self):
        for record in self:
            record.hub_count = len(record.hub_vm_ids)
            record.phone_count = len(record.phone_virtual_ids)
    
    def _compute_activity_logs(self):
        """Compute activity logs related to this disk"""
        for record in self:
            logs = self.env['sgt.activity.log'].search([
                ('model_name', '=', 'sgt.disk'),
                ('record_id', '=', record.id)
            ], order='action_date desc')
            record.activity_log_ids = logs

    def action_add_hub_vm(self):
        """Open wizard to add HUB VMs to this disk"""
        return {
            'name': 'Add HUB VMs',
            'type': 'ir.actions.act_window',
            'res_model': 'add.hub.vm.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_disk_id': self.id}
        }

    def action_add_virtual_phone(self):
        """Open wizard to add virtual phones to this disk"""
        return {
            'name': 'Add Virtual Phones',
            'type': 'ir.actions.act_window',
            'res_model': 'add.virtual.phone.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_disk_id': self.id,
                'default_create_new': True
            }
        }

    def action_unlink_server(self):
        """Unlink disk from server PC with confirmation"""
        if len(self) == 1:
            message = f"<p><strong>Bạn có chắc chắn muốn gỡ liên kết Disk này khỏi Server PC không?</strong></p>"
            message += f"<p><strong>Disk:</strong> {self.disk_title}</p>"
            message += f"<p><strong>Server PC:</strong> {self.server_pc_id.server_title if self.server_pc_id else 'N/A'}</p>"
            if self.hub_count > 0:
                message += f"<p><strong>⚠️ Cảnh báo:</strong> Disk này có {self.hub_count} HUB VM(s) đang hoạt động.</p>"
            if self.phone_count > 0:
                message += f"<p><strong>⚠️ Cảnh báo:</strong> Disk này có {self.phone_count} Virtual Phone(s) đang hoạt động.</p>"
            message += "<p><strong>Disk sẽ không bị xóa, chỉ gỡ liên kết khỏi Server PC này.</strong></p>"
        else:
            message = f"<p><strong>Bạn có chắc chắn muốn gỡ liên kết {len(self)} Disk(s) khỏi Server PC không?</strong></p>"
            message += "<p><strong>Các Disk sẽ không bị xóa, chỉ gỡ liên kết.</strong></p>"
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Xác nhận gỡ liên kết Disk',
            'res_model': 'confirm.unlink.disk.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_message': message,
                'default_disk_ids': ','.join(str(id) for id in self.ids)
            }
        }

    # ==================== LOGGING TRIGGERS ====================
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to log record creation and initial relationships"""
        records = super(Disk, self).create(vals_list)
        
        for record, vals in zip(records, vals_list):
            # Log creation
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='create',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.disk_title,
                    description=f"Created Disk: {record.disk_title}",
                    new_values=vals
                )
            except:
                pass
            
            # Log initial Many2one relationship (server_pc_id) if set during creation
            if 'server_pc_id' in vals and vals['server_pc_id']:
                try:
                    server = self.env['sgt.server.pc'].browse(vals['server_pc_id'])
                    if server.exists():
                        self.env['sgt.activity.log'].log_activity(
                            action_type='link',
                            model_name=self._name,
                            record_id=record.id,
                            record_name=record.disk_title,
                            description=f"Linked to Server PC: {server.server_title or server.name}",
                            relation_model='sgt.server.pc',
                            relation_record_id=server.id,
                            relation_record_name=server.server_title or server.name
                        )
                except:
                    pass
        
        return records

    def write(self, vals):
        """Override write to log record updates and relationship changes"""
        old_values_list = []
        old_server_pc_ids = []
        
        for record in self:
            old_values = {}
            for field in vals.keys():
                if hasattr(record, field):
                    old_values[field] = getattr(record, field)
            old_values_list.append(old_values)
            
            # Store old server_pc_id
            old_server_pc_ids.append(record.server_pc_id.id if record.server_pc_id else False)
        
        result = super(Disk, self).write(vals)
        
        for record, old_values, old_server_pc_id in zip(self, old_values_list, old_server_pc_ids):
            # Log regular field updates
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='write',
                    model_name=self._name,
                    record_id=record.id,
                    record_name=record.disk_title,
                    description=f"Updated Disk: {record.disk_title}",
                    old_values=old_values,
                    new_values=vals
                )
            except:
                pass
            
            # Log Many2one relationship changes (server_pc_id)
            if 'server_pc_id' in vals:
                new_server_pc_id = record.server_pc_id.id if record.server_pc_id else False
                
                # If server changed (not just set to same value)
                if old_server_pc_id != new_server_pc_id:
                    # Log unlink from old server
                    if old_server_pc_id:
                        try:
                            old_server = self.env['sgt.server.pc'].browse(old_server_pc_id)
                            if old_server.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='unlink_relation',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.disk_title,
                                    description=f"Unlinked from Server PC: {old_server.server_title or old_server.name}",
                                    relation_model='sgt.server.pc',
                                    relation_record_id=old_server_pc_id,
                                    relation_record_name=old_server.server_title or old_server.name
                                )
                        except:
                            pass
                    
                    # Log link to new server
                    if new_server_pc_id:
                        try:
                            new_server = self.env['sgt.server.pc'].browse(new_server_pc_id)
                            if new_server.exists():
                                self.env['sgt.activity.log'].log_activity(
                                    action_type='link',
                                    model_name=self._name,
                                    record_id=record.id,
                                    record_name=record.disk_title,
                                    description=f"Linked to Server PC: {new_server.server_title or new_server.name}",
                                    relation_model='sgt.server.pc',
                                    relation_record_id=new_server_pc_id,
                                    relation_record_name=new_server.server_title or new_server.name
                                )
                        except:
                            pass
        
        return result

    def unlink(self):
        """Override unlink with logging"""
        records_info = []
        for record in self:
            records_info.append({
                'name': record.disk_title,
                'values': {'disk_id': record.disk_id, 'name': record.name, 'status': record.status}
            })
        
        result = super(Disk, self).unlink()
        
        for record_info in records_info:
            try:
                self.env['sgt.activity.log'].log_activity(
                    action_type='unlink',
                    model_name=self._name,
                    record_id=0,
                    record_name=record_info['name'],
                    description=f"Deleted Disk: {record_info['name']}",
                    old_values=record_info['values']
                )
            except:
                pass
        return result
    
    def action_delete_with_confirmation(self):
        """Action to delete disk with confirmation - called from button"""
        if len(self) == 1:
            message = f"<p><strong>Bạn có chắc chắn muốn xóa Disk này không?</strong></p>"
            message += f"<p><strong>Tên:</strong> {self.disk_title}</p>"
            if self.hub_count > 0:
                message += f"<p><strong>⚠️ Cảnh báo:</strong> Disk này có {self.hub_count} HUB VM(s) được liên kết.</p>"
            if self.phone_count > 0:
                message += f"<p><strong>⚠️ Cảnh báo:</strong> Disk này có {self.phone_count} Virtual Phone(s) được liên kết.</p>"
            message += "<p><strong>Việc xóa sẽ không thể hoàn tác!</strong></p>"
        else:
            message = f"<p><strong>Bạn có chắc chắn muốn xóa {len(self)} Disk(s) này không?</strong></p>"
            message += "<p><strong>Việc xóa sẽ không thể hoàn tác!</strong></p>"
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Xác nhận xóa Disk',
            'res_model': 'confirm.delete.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_message': message,
                'default_model_name': self._name,
                'default_record_ids': ','.join(str(id) for id in self.ids)
            }
        }
