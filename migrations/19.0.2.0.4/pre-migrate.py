# -*- coding: utf-8 -*-
"""
Migration script to clean up detailed permissions before removing them from code
This removes all detailed security groups and their associated record rules
SAFE TO RUN MULTIPLE TIMES - Will only clean up if data exists
"""

def migrate(cr, version):
    """
    Clean up detailed permissions data before module update
    This script is IDEMPOTENT - safe to run multiple times
    """
    
    print("=" * 80)
    print("🔧 Starting migration: Cleaning up detailed permissions...")
    print("=" * 80)
    
    # List of detailed group XML IDs to remove
    detailed_groups = [
        'group_access_server_pc',
        'group_access_laptop_pc',
        'group_access_phone',
        'group_access_disk',
        'group_access_hub_vm',
        'group_access_sdt',
        'group_access_gmail',
        'group_access_librewolf_profile',
        'group_access_facebook',
        'group_access_instagram',
        'group_access_thread',
        'group_access_linkedin',
        'group_access_fanpage',
        'group_access_group_fb',
        'group_access_shopee',
        'group_access_tiktok',
        'group_access_twitter',
        'group_access_viber',
        'group_access_whatsapp',
        'group_access_youtube',
        'group_access_zalo',
        'group_access_activity_log',
    ]
    
    # Step 1: Find all group IDs (both by XML ID and by name pattern)
    group_ids = []
    
    # Method 1: Find by XML ID
    for group_xmlid in detailed_groups:
        cr.execute("""
            SELECT res_id 
            FROM ir_model_data 
            WHERE module = 'sgt_social_maintenance' 
            AND name = %s 
            AND model = 'res.groups'
        """, (group_xmlid,))
        result = cr.fetchone()
        if result:
            group_ids.append(result[0])
    
    # Method 2: Find by name pattern (in case XML IDs were deleted but groups remain)
    # In Odoo 19, name field is JSONB, so we need to cast to text
    if group_ids:
        cr.execute("""
            SELECT id 
            FROM res_groups 
            WHERE name::text LIKE '%SGT Social: Access%'
            AND id NOT IN %s
        """, (tuple(group_ids),))
    else:
        cr.execute("""
            SELECT id 
            FROM res_groups 
            WHERE name::text LIKE '%SGT Social: Access%'
        """)
    
    additional_groups = [row[0] for row in cr.fetchall()]
    if additional_groups:
        print(f"⚠️  Found {len(additional_groups)} additional groups by name pattern: {additional_groups}")
        group_ids.extend(additional_groups)
    
    # Remove duplicates
    group_ids = list(set(group_ids))
    
    if not group_ids:
        print("✅ No detailed groups found to clean up - database is clean!")
        print("=" * 80)
        return
    
    print(f"📋 Found {len(group_ids)} detailed groups to clean up: {group_ids}")
    
    # Step 2: Remove record rules associated with these groups
    cr.execute("""
        DELETE FROM rule_group_rel 
        WHERE group_id IN %s
    """, (tuple(group_ids),))
    deleted_rule_rels = cr.rowcount
    print(f"🗑️  Removed {deleted_rule_rels} record rule associations")
    
    # Step 3: Remove groups from users
    cr.execute("""
        DELETE FROM res_groups_users_rel 
        WHERE gid IN %s
    """, (tuple(group_ids),))
    deleted_user_rels = cr.rowcount
    print(f"🗑️  Removed {deleted_user_rels} user-group associations")
    
    # Step 4: Remove implied groups relationships
    cr.execute("""
        DELETE FROM res_groups_implied_rel 
        WHERE gid IN %s OR hid IN %s
    """, (tuple(group_ids), tuple(group_ids)))
    deleted_implied = cr.rowcount
    print(f"🗑️  Removed {deleted_implied} implied group relationships")
    
    # Step 5: Remove model access rights
    cr.execute("""
        DELETE FROM ir_model_access 
        WHERE group_id IN %s
    """, (tuple(group_ids),))
    deleted_access = cr.rowcount
    print(f"🗑️  Removed {deleted_access} model access rights")
    
    # Step 6: Remove the groups themselves
    cr.execute("""
        DELETE FROM res_groups 
        WHERE id IN %s
    """, (tuple(group_ids),))
    deleted_groups = cr.rowcount
    print(f"🗑️  Removed {deleted_groups} security groups")
    
    # Step 7: Remove ir_model_data entries for groups
    cr.execute("""
        DELETE FROM ir_model_data 
        WHERE module = 'sgt_social_maintenance' 
        AND name IN %s 
        AND model = 'res.groups'
    """, (tuple(detailed_groups),))
    deleted_group_data = cr.rowcount
    print(f"🗑️  Removed {deleted_group_data} group ir_model_data entries")
    
    # Step 8: Clean up record rules
    detailed_rules = [
        'rule_server_pc_access_control',
        'rule_phone_access_control',
        'rule_disk_access_control',
        'rule_hub_vm_access_control',
        'rule_tiktok_access_control',
        'rule_gmail_access_control',
        'rule_librewolf_profile_access_control',
        'rule_laptop_pc_access_control',
        'rule_sdt_access_control',
        'rule_facebook_access_control',
        'rule_instagram_access_control',
        'rule_thread_access_control',
        'rule_linkedin_access_control',
        'rule_fanpage_access_control',
        'rule_group_fb_access_control',
        'rule_shopee_access_control',
        'rule_twitter_access_control',
        'rule_viber_access_control',
        'rule_whatsapp_access_control',
        'rule_youtube_access_control',
        'rule_zalo_access_control',
        'rule_activity_log_access_control',
    ]
    
    # Find rule IDs
    rule_ids = []
    for rule_xmlid in detailed_rules:
        cr.execute("""
            SELECT res_id 
            FROM ir_model_data 
            WHERE module = 'sgt_social_maintenance' 
            AND name = %s 
            AND model = 'ir.rule'
        """, (rule_xmlid,))
        result = cr.fetchone()
        if result:
            rule_ids.append(result[0])
    
    if rule_ids:
        print(f"📋 Found {len(rule_ids)} detailed rules to remove")
        
        # Remove rule-group associations first (if any remain)
        cr.execute("""
            DELETE FROM rule_group_rel 
            WHERE rule_id IN %s
        """, (tuple(rule_ids),))
        if cr.rowcount > 0:
            print(f"🗑️  Removed {cr.rowcount} additional rule-group associations")
        
        # Remove the rules
        cr.execute("""
            DELETE FROM ir_rule 
            WHERE id IN %s
        """, (tuple(rule_ids),))
        deleted_rules = cr.rowcount
        print(f"🗑️  Removed {deleted_rules} record rules")
        
        # Remove ir_model_data entries for rules
        cr.execute("""
            DELETE FROM ir_model_data 
            WHERE module = 'sgt_social_maintenance' 
            AND name IN %s 
            AND model = 'ir.rule'
        """, (tuple(detailed_rules),))
        deleted_rule_data = cr.rowcount
        print(f"🗑️  Removed {deleted_rule_data} rule ir_model_data entries")
    else:
        print("✅ No detailed rules found to clean up")
    
    # Step 9: Clean up access_* fields from res_users table (if they exist)
    print("\n🔍 Checking for access_* fields in res_users table...")
    
    # Get list of access_* columns
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'res_users' 
        AND column_name LIKE 'access_%'
    """)
    access_columns = [row[0] for row in cr.fetchall()]
    
    if access_columns:
        print(f"📋 Found {len(access_columns)} access_* columns to remove: {access_columns}")
        
        # Remove ir_model_fields entries
        cr.execute("""
            DELETE FROM ir_model_fields 
            WHERE model = 'res.users' 
            AND name LIKE 'access_%'
        """)
        deleted_fields = cr.rowcount
        print(f"🗑️  Removed {deleted_fields} field metadata entries")
        
        # Drop the columns from database
        for column in access_columns:
            try:
                cr.execute(f"""
                    ALTER TABLE res_users 
                    DROP COLUMN IF EXISTS {column}
                """)
                print(f"🗑️  Dropped column: {column}")
            except Exception as e:
                print(f"⚠️  Could not drop column {column}: {e}")
    else:
        print("✅ No access_* fields found in res_users table")
    
    print("\n" + "=" * 80)
    print("✅ Migration completed successfully!")
    print("   - Detailed security groups removed")
    print("   - All foreign key constraints cleaned up")
    print("   - Database is ready for the new version")
    print("=" * 80)
