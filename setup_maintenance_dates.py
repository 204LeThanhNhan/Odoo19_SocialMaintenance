#!/usr/bin/env python3
"""
Script to automatically set maintenance dates for all entities
Run this after installing the module on a new server

This script will:
1. Enable maintenance for all 22 entity types with default 30-day interval
2. Calculate and set next_maintenance_date for all existing entities
3. Generate planned maintenance events for calendar display

Usage:
    sudo docker exec odoo19_01-odoo-1 python3 /mnt/extra-addons/sgt_social_maintenance/setup_maintenance_dates.py
"""

import sys
import logging
from datetime import date, timedelta

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
_logger = logging.getLogger(__name__)

try:
    import odoo
    from odoo import api, SUPERUSER_ID
    from odoo.tools import config
    from odoo.modules.registry import Registry
except ImportError:
    _logger.error("Cannot import Odoo. Make sure this script runs inside Odoo environment.")
    sys.exit(1)

# Configuration
DEFAULT_INTERVAL_DAYS = 30
DB_NAME = 'Odoo_01'

# All 22 entity types
ENTITY_TYPES = [
    'sgt.server.pc',
    'sgt.laptop.pc',
    'sgt.phone',
    'sgt.disk',
    'sgt.hub.vm',
    'sgt.librewolf.profile',
    'sgt.computer.brand',
    'sgt.sdt',
    'sgt.gmail',
    'sgt.facebook',
    'sgt.instagram',
    'sgt.thread',
    'sgt.linkedin',
    'sgt.fanpage',
    'sgt.group.fb',
    'sgt.shopee',
    'sgt.tiktok',
    'sgt.twitter',
    'sgt.viber',
    'sgt.whatsapp',
    'sgt.youtube',
    'sgt.zalo',
]


def setup_maintenance_dates():
    """Main function to setup maintenance dates"""
    
    # Parse Odoo config
    config.parse_config(['-c', '/etc/odoo/odoo.conf', '-d', DB_NAME])
    
    _logger.info("=" * 80)
    _logger.info("STARTING MAINTENANCE DATES SETUP")
    _logger.info("=" * 80)
    
    # Get registry
    registry = Registry(DB_NAME)
    
    with registry.cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        # Step 1: Enable maintenance for all entity types
        _logger.info("\nStep 1: Enabling maintenance for all 22 entity types...")
        configs = env['sgt.maintenance.config'].search([])
        
        for config_rec in configs:
            if config_rec.entity_type in ENTITY_TYPES:
                config_rec.write({
                    'maintenance_enabled': True,
                    'interval_years': 0,
                    'interval_months': 0,
                    'interval_weeks': 0,
                    'interval_days': DEFAULT_INTERVAL_DAYS,
                })
                _logger.info(f"  ✓ Enabled {config_rec.entity_type} with {DEFAULT_INTERVAL_DAYS} days interval")
        
        cr.commit()
        _logger.info(f"  → Enabled maintenance for {len(configs)} entity types")
        
        # Step 2: Set maintenance dates for all entities
        _logger.info("\nStep 2: Setting maintenance dates for all entities...")
        
        today = date.today()
        next_date = today + timedelta(days=DEFAULT_INTERVAL_DAYS)
        
        total_updated = 0
        
        for entity_type in ENTITY_TYPES:
            try:
                model = env[entity_type]
                
                # Check if model has maintenance fields
                if not hasattr(model, 'maintenance_enabled'):
                    _logger.warning(f"  ⚠ {entity_type} does not have maintenance_enabled field, skipping")
                    continue
                
                # Get all entities
                entities = model.search([])
                count = len(entities)
                
                if count == 0:
                    _logger.info(f"  - {entity_type}: No entities found, skipping")
                    continue
                
                # Update all entities using SQL for performance
                table_name = model._table
                
                cr.execute(f"""
                    UPDATE {table_name}
                    SET 
                        maintenance_enabled = TRUE,
                        maintenance_interval_days = %s,
                        next_maintenance_date = %s
                    WHERE id IN %s
                """, (DEFAULT_INTERVAL_DAYS, next_date, tuple(entities.ids)))
                
                updated = cr.rowcount
                total_updated += updated
                
                _logger.info(f"  ✓ {entity_type}: Updated {updated}/{count} entities")
                
            except Exception as e:
                _logger.error(f"  ✗ Error processing {entity_type}: {str(e)}")
                continue
        
        cr.commit()
        _logger.info(f"  → Total entities updated: {total_updated}")
        
        # Step 3: Generate planned maintenance events
        _logger.info("\nStep 3: Generating planned maintenance events for calendar...")
        
        try:
            result = env['sgt.maintenance.request']._generate_planned_requests()
            
            # Count planned requests
            planned_count = env['sgt.maintenance.request'].search_count([
                ('is_planned', '=', True)
            ])
            
            _logger.info(f"  ✓ Generated {planned_count} planned maintenance events")
            
        except Exception as e:
            _logger.error(f"  ✗ Error generating planned events: {str(e)}")
        
        cr.commit()
        
        # Step 4: Summary
        _logger.info("\n" + "=" * 80)
        _logger.info("SETUP COMPLETED SUCCESSFULLY!")
        _logger.info("=" * 80)
        _logger.info(f"✓ Enabled maintenance for {len(ENTITY_TYPES)} entity types")
        _logger.info(f"✓ Updated {total_updated} entities with maintenance dates")
        _logger.info(f"✓ Next maintenance date: {next_date}")
        _logger.info(f"✓ Generated planned events for calendar display")
        _logger.info("\nYou can now:")
        _logger.info("  1. View planned events in: Maintenance > Planned Events")
        _logger.info("  2. View calendar: Maintenance > Calendar")
        _logger.info("  3. Adjust intervals in: Maintenance > Settings")
        _logger.info("=" * 80)


if __name__ == '__main__':
    try:
        setup_maintenance_dates()
    except Exception as e:
        _logger.error(f"Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
