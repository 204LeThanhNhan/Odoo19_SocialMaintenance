{
    "name": "SGT Social Maintenance (Odoo 19)",
    "version": "19.0.3.0.1",
    "category": "Maintenance",
    "summary": "Comprehensive social media and infrastructure asset management system",
    "description": """
        SGT Social Maintenance Module
        ==============================
        
        Manage complete infrastructure and social media assets:
        
        Infrastructure:
        - Server PC and Physical Phones
        - Disks and Storage
        - HUB VM (Virtual Machines)
        - Laptop PC
        
        Communication:
        - Phone Numbers (SĐT)
        - Gmail Accounts
        - LibreWolf Browser Profiles
        
        Social Media:
        - Facebook, Instagram, Threads
        - LinkedIn, Youtube
        - Fanpage, Group FB
        - Shopee, TikTok, Twitter (X)
        - Viber, WhatsApp, Zalo
        
        Features:
        - Hierarchy tracking (Account → Gmail → HUB → Disk → Server)
        - Relationship management
        - Status tracking
        - Comprehensive reporting
    """,
    "author": "SGT",
    "license": "LGPL-3",
    "depends": ["base", "hr"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/maintenance_type_data.xml",
        "data/maintenance_cron.xml",
        "wizard/transfer_profile_wizard_views.xml",
        "wizard/confirm_delete_wizard_views.xml",
        "wizard/confirm_unlink_disk_wizard_views.xml",
        "wizard/confirm_unlink_wizard_views.xml",
        # System views (must be loaded before menu)
        "views/activity_log_views.xml",
        "views/menu.xml",
        # Maintenance views
        "views/maintenance_type_views.xml",
        "views/maintenance_request_views.xml",
        "views/maintenance_settings_views.xml",
        "views/maintenance_dashboard_views.xml",
        "views/planned_maintenance_event_views.xml",
        "views/maintenance_menu.xml",
        # Configuration
        "views/computer_brand_views.xml",
        # Infrastructure
        "views/server_pc_views.xml",
        "views/phone_views.xml",
        "views/disk_views.xml",
        "views/hub_vm_views.xml",
        "views/laptop_pc_views.xml",
        # Communication
        "views/sdt_views.xml",
        "views/gmail_views.xml",
        # Browser
        "views/librewolf_profile_views.xml",
        # Social Media
        "views/facebook_views.xml",
        "views/social_media_views.xml",
        "views/social_media_views2.xml",
        # Wizards
        "wizard/add_disk_wizard_views.xml",
        "wizard/add_hub_vm_wizard_views.xml",
        "wizard/add_virtual_phone_wizard_views.xml",
        "wizard/add_sdt_wizard_views.xml",
        "wizard/add_gmail_wizard_views.xml",
        "wizard/transfer_phone_wizard_views.xml",
        "wizard/add_librewolf_profile_wizard_views.xml",
        "wizard/add_librewolf_profile_to_server_wizard_views.xml",
        "wizard/add_social_account_wizard_views.xml",
        "wizard/add_zalo_wizard_views.xml",
        "wizard/add_social_to_profile_wizard_views.xml",
        "wizard/add_gmail_to_profile_wizard_views.xml",
        "wizard/add_facebook_to_hub_wizard_views.xml",
        "wizard/add_instagram_to_hub_wizard_views.xml",
        "wizard/add_thread_to_hub_wizard_views.xml",
        "wizard/add_linkedin_to_hub_wizard_views.xml",
        "wizard/add_tiktok_to_hub_wizard_views.xml",
        "wizard/add_twitter_to_hub_wizard_views.xml",
        "wizard/add_youtube_to_hub_wizard_views.xml",
        "wizard/add_shopee_to_hub_wizard_views.xml",
        "wizard/add_viber_to_hub_wizard_views.xml",
        "wizard/add_whatsapp_to_hub_wizard_views.xml",
        "wizard/add_fanpage_to_hub_wizard_views.xml",
        "wizard/add_group_fb_to_hub_wizard_views.xml",
        "wizard/add_facebook_to_phone_wizard_views.xml",
        "wizard/add_instagram_to_phone_wizard_views.xml",
        "wizard/add_thread_to_phone_wizard_views.xml",
        "wizard/add_linkedin_to_phone_wizard_views.xml",
        "wizard/add_tiktok_to_phone_wizard_views.xml",
        "wizard/add_twitter_to_phone_wizard_views.xml",
        "wizard/add_youtube_to_phone_wizard_views.xml",
        "wizard/add_shopee_to_phone_wizard_views.xml",
        "wizard/add_viber_to_phone_wizard_views.xml",
        "wizard/add_whatsapp_to_phone_wizard_views.xml",
        "wizard/add_fanpage_to_phone_wizard_views.xml",
        "wizard/add_group_fb_to_phone_wizard_views.xml",
        "wizard/add_facebook_to_server_wizard_views.xml",
        "wizard/add_instagram_to_server_wizard_views.xml",
        "wizard/add_thread_to_server_wizard_views.xml",
        "wizard/add_linkedin_to_server_wizard_views.xml",
        "wizard/add_tiktok_to_server_wizard_views.xml",
        "wizard/add_twitter_to_server_wizard_views.xml",
        "wizard/add_youtube_to_server_wizard_views.xml",
        "wizard/add_shopee_to_server_wizard_views.xml",
        "wizard/add_viber_to_server_wizard_views.xml",
        "wizard/add_whatsapp_to_server_wizard_views.xml",
        "wizard/add_fanpage_to_server_wizard_views.xml",
        "wizard/add_group_fb_to_server_wizard_views.xml",
    ],
    "demo": [
        "data/maintenance_demo_data.xml",
    ],
    "application": True,
    "installable": True,
}