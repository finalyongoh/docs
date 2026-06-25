import re

with open("artifacts/current/schema_draft.sql", "r") as f:
    sql = f.read()

# For repositories
if "visibility_status" not in sql:
    sql = re.sub(r"CREATE TABLE repositories \((.*?)\n\);", r"CREATE TABLE repositories (\1,\n    visibility_status varchar(50) NOT NULL DEFAULT 'VISIBLE',\n    CHECK(visibility_status in ('EXCLUDED', 'HIDDEN', 'VISIBLE'))\n);", sql, flags=re.DOTALL)

# For read_statuses (maybe table is missing or column is missing)
if "read_statuses" not in sql:
    sql += """\nCREATE TABLE read_statuses (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    status varchar(50) NOT NULL DEFAULT 'UNREAD',
    CHECK(status in ('FOLLOW_UP', 'READ', 'UNREAD'))
);\n"""

with open("artifacts/current/schema_draft.sql", "w") as f:
    f.write(sql)
