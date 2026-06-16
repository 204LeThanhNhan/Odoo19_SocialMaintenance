from odoo import models, fields, api


class MaintenanceType(models.Model):
    _name = 'sgt.maintenance.type'
    _description = 'Maintenance Type'
    _order = 'name'

    name = fields.Char(string='Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
    applicable_model_ids = fields.Many2many(
        'ir.model',
        'maintenance_type_model_rel',
        'type_id',
        'model_id',
        string='Applicable Models',
        help='Models that can use this maintenance type'
    )
    active = fields.Boolean(string='Active', default=True)
    color = fields.Integer(string='Color Index', default=0)
    
    # Statistics
    request_count = fields.Integer(
        string='Request Count',
        compute='_compute_request_count'
    )

    @api.depends('name')
    def _compute_request_count(self):
        """Compute number of maintenance requests using this type"""
        for record in self:
            record.request_count = self.env['sgt.maintenance.request'].search_count([
                ('maintenance_type_id', '=', record.id)
            ])

    def action_view_requests(self):
        """View all maintenance requests of this type"""
        self.ensure_one()
        return {
            'name': f'Maintenance Requests: {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'sgt.maintenance.request',
            'view_mode': 'list,form,calendar,kanban',
            'domain': [('maintenance_type_id', '=', self.id)],
            'context': {'default_maintenance_type_id': self.id}
        }
