def migrate(cr, version):
    """
    Migration for Group FB changes:
    - Remove link_hub_id field
    """
    # Drop the link_hub_id foreign key and column
    cr.execute("ALTER TABLE sgt_group_fb DROP CONSTRAINT IF EXISTS sgt_group_fb_link_hub_id_fkey;")
    cr.execute("ALTER TABLE sgt_group_fb DROP COLUMN IF EXISTS link_hub_id;")

