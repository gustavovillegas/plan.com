-- Grant privileges (requires admin/root user)
-- This file should be run separately with root/admin privileges if needed
-- The dataeng user typically doesn't have permission to grant privileges

GRANT ALL PRIVILEGES ON plancom_data.* TO 'dataeng'@'%';
GRANT ALL PRIVILEGES ON staging.* TO 'dataeng'@'%';
GRANT ALL PRIVILEGES ON analytics.* TO 'dataeng'@'%';

-- Grant read-only access to performance_schema for introspection tools (marimo, etc.)
GRANT SELECT ON performance_schema.* TO 'dataeng'@'%';
FLUSH PRIVILEGES;

