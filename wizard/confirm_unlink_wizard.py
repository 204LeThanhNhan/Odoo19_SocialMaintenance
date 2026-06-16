from odoo import models, fields, api


class ConfirmUnlinkWizard(models.TransientModel):
    _name = 'confirm.unlink.wizard'
    _description = 'Confirm Unlink Operation'

    message = fields.Text(string='Message', readonly=True)
    model_name = fields.Char(string='Model Name', readonly=True)
    record_id = fields.Integer(string='Record ID', readonly=True)
    field_name = fields.Char(string='Field Name', readonly=True)
    action_method = fields.Char(string='Action Method', readonly=True)

    def action_confirm_unlink(self):
        """Confirm and perform the unlink operation"""
        if self.model_name and self.record_id and self.action_method:
            record = self.env[self.model_name].browse(self.record_id)
            if record.exists() and hasattr(record, self.action_method):
                # Call the actual unlink method
                method = getattr(record, self.action_method)
                if callable(method):
                    return method()
        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self):
        """Cancel the unlink operation"""
        return {'type': 'ir.actions.act_window_close'}