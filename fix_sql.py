import re

with open("artifacts/current/schema_draft.sql", "r") as f:
    sql = f.read()

# remove the CREATE TYPE enums I added earlier
sql = re.sub(r"-- Enums\n.*?READ', 'UNREAD'\);\n+", "", sql, flags=re.DOTALL)

replacements = [
    (r"status varchar\(50\) NOT NULL DEFAULT 'ACTIVE'(.*?)\)", r"status varchar(50) NOT NULL DEFAULT 'ACTIVE',\n    CHECK(status in ('ACTIVE', 'SUSPENDED', 'WITHDRAWN'))\1)"),
    (r"visibility_status varchar\(50\) NOT NULL DEFAULT 'VISIBLE'(.*?)\)", r"visibility_status varchar(50) NOT NULL DEFAULT 'VISIBLE',\n    CHECK(visibility_status in ('EXCLUDED', 'HIDDEN', 'VISIBLE'))\1)"),
    (r"status varchar\(50\) NOT NULL DEFAULT 'PUBLISHED'(.*?)\)", r"status varchar(50) NOT NULL DEFAULT 'PUBLISHED',\n    CHECK(status in ('DELETED', 'HIDDEN', 'PUBLISHED'))\1)"),
    (r"status varchar\(50\) NOT NULL DEFAULT 'UNREAD'(.*?)\)", r"status varchar(50) NOT NULL DEFAULT 'UNREAD',\n    CHECK(status in ('FOLLOW_UP', 'READ', 'UNREAD'))\1)")
]

for old, new in replacements:
    sql = re.sub(old, new, sql, flags=re.DOTALL)

with open("artifacts/current/schema_draft.sql", "w") as f:
    f.write(sql)

