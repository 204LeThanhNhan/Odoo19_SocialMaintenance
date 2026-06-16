def migrate(cr, version):
    """Drop foreign key constraint and column for link_hr field"""
    cr.execute("ALTER TABLE sgt_sdt DROP CONSTRAINT IF EXISTS sgt_sdt_link_hr_fkey;")
    cr.execute("ALTER TABLE sgt_sdt DROP COLUMN IF EXISTS link_hr;")