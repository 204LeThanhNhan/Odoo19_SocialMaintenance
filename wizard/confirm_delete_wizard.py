from odoo import models, fields, api


class ConfirmDeleteWizard(models.TransientModel):
    _name = 'confirm.delete.wizard'
    _description = 'Confirm Delete Wizard'

    message = fields.Html(string='Message', readonly=True)
    model_name = fields.Char(string='Model Name', readonly=True)
    record_ids = fields.Char(string='Record IDs', readonly=True)

    def action_confirm_delete(self):
        """Confirm and proceed with deletion"""
        if self.model_name and self.record_ids:
            record_ids = [int(x) for x in self.record_ids.split(',')]
            records = self.env[self.model_name].browse(record_ids)
            
            # Call the unlink method directly
            records.unlink()
        
        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self):
        """Cancel deletion"""
        return {'type': 'ir.actions.act_window_close'}