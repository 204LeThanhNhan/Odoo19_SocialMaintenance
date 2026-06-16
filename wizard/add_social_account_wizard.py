from odoo import models, fields, api


class AddSocialAccountWizard(models.TransientModel):
    _name = 'add.social.account.wizard'
    _description = 'Add Social Account to Gmail'

    gmail_id = fields.Many2one('sgt.gmail', string='Gmail', required=True, readonly=True)
    
    social_type = fields.Selection([
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('youtube', 'Youtube'),
        ('linkedin', 'LinkedIn'),
        ('tiktok', 'TikTok'),
        ('twitter', 'Twitter (X)'),
        ('thread', 'Threads'),
    ], string='Social Media Type', required=True)
    
    # Common fields
    username = fields.Char(string='Username/UID')
    name = fields.Char(string='Name')
    password = fields.Char(string='Password')
    two_fa = fields.Char(string='2FA')
    status = fields.Selection([
        ('active', 'Active'),
        ('die', 'Die'),
        ('cp', 'CP')
    ], string='Status', default='active')
    note = fields.Text(string='Note')

    def action_create_social_account(self):
        """Create social media account linked to Gmail"""
        self.ensure_one()
        
        # Common values
        common_vals = {
            'link_gmail_id': self.gmail_id.id,
            'status': self.status,
        }
        
        # Create based on social type
        if self.social_type == 'facebook':
            self.env['sgt.facebook'].create({
                'fb_uid': self.username,
                'fb_name': self.name,
                'fb_pass': self.password,
                'fb_2fa': self.two_fa,
                'note': self.note,
                **common_vals
            })
        elif self.social_type == 'instagram':
            self.env['sgt.instagram'].create({
                'ig_username': self.username,
                'ig_name': self.name,
                'ig_pass': self.password,
                'two_fa': self.two_fa,
                'notes': self.note,
                **common_vals
            })
        elif self.social_type == 'youtube':
            self.env['sgt.youtube'].create({
                'youtube_username': self.username,
                'youtube_pass': self.password,
                'note': self.note,
                **common_vals
            })
        elif self.social_type == 'linkedin':
            self.env['sgt.linkedin'].create({
                'linkedin_username': self.username,
                'linkedin_name': self.name,
                'linkedin_pass': self.password,
                'two_fa': self.two_fa,
                'note': self.note,
                **common_vals
            })
        elif self.social_type == 'tiktok':
            self.env['sgt.tiktok'].create({
                'tiktok_username': self.username,
                'tiktok_name': self.name,
                'tiktok_pass': self.password,
                'two_fa': self.two_fa,
                'note': self.note,
                **common_vals
            })
        elif self.social_type == 'twitter':
            self.env['sgt.twitter'].create({
                'twitter_username': self.username,
                'twitter_name': self.name,
                'twitter_pass': self.password,
                'two_fa': self.two_fa,
                'note': self.note,
                **common_vals
            })
        elif self.social_type == 'thread':
            self.env['sgt.thread'].create({
                'thread_username': self.username,
                'thread_name': self.name,
                'thread_pass': self.password,
                'two_fa': self.two_fa,
                'note': self.note,
                **common_vals
            })
        
        return {'type': 'ir.actions.act_window_close'}
