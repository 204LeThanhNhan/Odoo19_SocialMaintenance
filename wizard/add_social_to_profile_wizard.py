from odoo import models, fields, api


class AddSocialToProfileWizard(models.TransientModel):
    _name = 'add.social.to.profile.wizard'
    _description = 'Add Social Media Account to Profile'

    profile_id = fields.Many2one('sgt.librewolf.profile', string='Profile', required=True)
    social_type = fields.Selection([
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('thread', 'Thread'),
        ('linkedin', 'LinkedIn'),
        ('tiktok', 'TikTok'),
        ('twitter', 'Twitter'),
        ('youtube', 'Youtube'),
        ('shopee', 'Shopee'),
        ('viber', 'Viber'),
        ('whatsapp', 'WhatsApp'),
    ], string='Social Media Type', required=True)
    
    action_type = fields.Selection([
        ('select', 'Select Existing Account'),
        ('create', 'Create New Account')
    ], string='Action', default='select', required=True)
    
    # Fields for selecting existing accounts
    facebook_ids = fields.Many2many('sgt.facebook', 'wizard_facebook_rel', 'wizard_id', 'facebook_id',
                                     string='Facebook Accounts',
                                     help='Facebook can be on multiple profiles')
    instagram_ids = fields.Many2many('sgt.instagram', 'wizard_instagram_rel', 'wizard_id', 'instagram_id',
                                      string='Instagram Accounts',
                                      help='Instagram can be on multiple profiles')
    thread_ids = fields.Many2many('sgt.thread', 'wizard_thread_rel', 'wizard_id', 'thread_id',
                                   string='Thread Accounts',
                                   help='Thread can be on multiple profiles')
    linkedin_ids = fields.Many2many('sgt.linkedin', 'wizard_linkedin_rel', 'wizard_id', 'linkedin_id',
                                     string='LinkedIn Accounts',
                                     help='LinkedIn can be on multiple profiles')
    tiktok_ids = fields.Many2many('sgt.tiktok', 'wizard_tiktok_rel', 'wizard_id', 'tiktok_id',
                                   string='TikTok Accounts',
                                   help='TikTok can be on multiple profiles')
    twitter_ids = fields.Many2many('sgt.twitter', 'wizard_twitter_rel', 'wizard_id', 'twitter_id',
                                    string='Twitter Accounts',
                                    help='Twitter can be on multiple profiles')
    youtube_ids = fields.Many2many('sgt.youtube', 'wizard_youtube_rel', 'wizard_id', 'youtube_id',
                                    string='Youtube Accounts',
                                    help='Youtube can be on multiple profiles')
    shopee_ids = fields.Many2many('sgt.shopee', 'wizard_shopee_rel', 'wizard_id', 'shopee_id',
                                   string='Shopee Accounts',
                                   help='Shopee can be on multiple profiles')
    viber_ids = fields.Many2many('sgt.viber', 'wizard_viber_rel', 'wizard_id', 'viber_id',
                                  string='Viber Accounts',
                                  help='Viber can be on multiple profiles')
    whatsapp_ids = fields.Many2many('sgt.whatsapp', 'wizard_whatsapp_rel', 'wizard_id', 'whatsapp_id',
                                     string='WhatsApp Accounts',
                                     help='WhatsApp can be on multiple profiles')

    def action_add_account(self):
        """Add selected account to profile or create new"""
        self.ensure_one()
        
        if self.action_type == 'select':
            # Link existing account to profile
            field_map = {
                'facebook': 'facebook_ids',  # Many2many
                'instagram': 'instagram_ids',  # Many2many
                'thread': 'thread_ids',  # Many2many
                'linkedin': 'linkedin_ids',  # Many2many
                'tiktok': 'tiktok_ids',  # Many2many
                'twitter': 'twitter_ids',  # Many2many
                'youtube': 'youtube_ids',  # Many2many
                'shopee': 'shopee_ids',  # Many2many
                'viber': 'viber_ids',  # Many2many
                'whatsapp': 'whatsapp_ids',  # Many2many
            }
            
            field_name = field_map.get(self.social_type)
            if field_name:
                if self.social_type in ['facebook', 'instagram', 'thread', 'linkedin', 'shopee', 'tiktok', 'twitter', 'viber', 'whatsapp', 'youtube']:
                    # Facebook, Instagram, Thread, LinkedIn, Shopee, TikTok, Twitter, Viber, WhatsApp and Youtube are Many2many
                    accounts = self[field_name]
                    if accounts:
                        # Add profile to each account
                        for account in accounts:
                            account.write({'link_profile_ids': [(4, self.profile_id.id)]})
                        return {'type': 'ir.actions.client', 'tag': 'reload'}
                else:
                    # Other accounts are Many2one
                    account = self[field_name]
                    if account:
                        account.write({'link_profile_id': self.profile_id.id})
                        return {'type': 'ir.actions.client', 'tag': 'reload'}
        
        else:  # create new
            # Open form to create new account
            model_map = {
                'facebook': 'sgt.facebook',
                'instagram': 'sgt.instagram',
                'thread': 'sgt.thread',
                'linkedin': 'sgt.linkedin',
                'tiktok': 'sgt.tiktok',
                'twitter': 'sgt.twitter',
                'youtube': 'sgt.youtube',
                'shopee': 'sgt.shopee',
                'viber': 'sgt.viber',
                'whatsapp': 'sgt.whatsapp',
            }
            
            model_name = model_map.get(self.social_type)
            if model_name:
                context = {}
                if self.social_type in ['facebook', 'instagram', 'thread', 'linkedin', 'shopee', 'tiktok', 'twitter', 'viber', 'whatsapp', 'youtube']:
                    # Facebook, Instagram, Thread, LinkedIn, Shopee, TikTok, Twitter, Viber, WhatsApp and Youtube use Many2many
                    context = {'default_link_profile_ids': [(6, 0, [self.profile_id.id])]}
                else:
                    context = {'default_link_profile_id': self.profile_id.id}
                
                return {
                    'name': f'Create {self.social_type.title()} Account',
                    'type': 'ir.actions.act_window',
                    'res_model': model_name,
                    'view_mode': 'form',
                    'target': 'new',
                    'context': context
                }
        
        return {'type': 'ir.actions.client', 'tag': 'reload'}
