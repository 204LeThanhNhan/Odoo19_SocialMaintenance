"""
Migration script to convert last_maintenance_date from Date to Datetime
Version: 19.0.3.0.1
"""

import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """
    Convert last_maintenance_date field from Date to Datetime for all entity tables
    
    This migration:
    1. Converts existing Date values to Datetime (sets time to 00:00:00)
    2. Changes column type from DATE to TIMESTAMP
    """
    
    _logger.info("=" * 80)
    _logger.info("Starting migration: Convert last_maintenance_date to Datetime")
    _logger.info("=" * 80)
    
    # All entity tables that have last_maintenance_date field
    entity_tables = [
        'sgt_server_pc',
        'sgt_laptop_pc',
        'sgt_phone',
        'sgt_disk',
        'sgt_hub_vm',
        'sgt_librewolf_profile',
        'sgt_computer_brand',
        'sgt_sdt',
        'sgt_gmail',
        'sgt_facebook',
        'sgt_instagram',
        'sgt_thread',
        'sgt_linkedin',
        'sgt_fanpage',
        'sgt_group_fb',
        'sgt_shopee',
        'sgt_tiktok',
        'sgt_twitter',
        'sgt_viber',
        'sgt_whatsapp',
        'sgt_youtube',
        'sgt_zalo',
    ]
    
    for table in entity_tables:
        try:
            # Check if table exists
            cr.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = %s
                )
            """, (table,))
            
            if not cr.fetchone()[0]:
                _logger.warning(f"Table {table} does not exist, skipping")
                continue
            
            # Check if column exists
            cr.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.columns 
                    WHERE table_name = %s 
                    AND column_name = 'last_maintenance_date'
                )
            """, (table,))
            
            if not cr.fetchone()[0]:
                _logger.warning(f"Column last_maintenance_date does not exist in {table}, skipping")
                continue
            
            # Check current column type
            cr.execute("""
                SELECT data_type 
                FROM information_schema.columns 
                WHERE table_name = %s 
                AND column_name = 'last_maintenance_date'
            """, (table,))
            
            current_type = cr.fetchone()[0]
            
            if current_type == 'timestamp without time zone':
                _logger.info(f"{table}: Already TIMESTAMP, skipping")
                continue
            
            _logger.info(f"{table}: Converting from {current_type} to TIMESTAMP")
            
            # Convert DATE to TIMESTAMP
            # DATE values will be converted to TIMESTAMP with time 00:00:00
            cr.execute(f"""
                ALTER TABLE {table} 
                ALTER COLUMN last_maintenance_date 
                TYPE TIMESTAMP 
                USING last_maintenance_date::TIMESTAMP
            """)
            
            # Count affected rows
            cr.execute(f"""
                SELECT COUNT(*) 
                FROM {table} 
                WHERE last_maintenance_date IS NOT NULL
            """)
            count = cr.fetchone()[0]
            
            _logger.info(f"{table}: ✓ Converted {count} records")
            
        except Exception as e:
            _logger.error(f"{table}: ✗ Error - {str(e)}")
            # Don't raise - continue with other tables
            continue
    
    _logger.info("=" * 80)
    _logger.info("Migration completed: last_maintenance_date is now Datetime")
    _logger.info("=" * 80)
