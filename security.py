"""Security and validation layer.

Responsibilities:
- Allow only whitelisted statement types (SELECT / INSERT / UPDATE / DELETE).
- Block dangerous keywords (DROP, TRUNCATE, ALTER, GRANT, ...) using
  word-boundary matching, so e.g. a column named "dropdown" is not
  falsely flagged.
- Enforce a single SQL statement (prevents "SELECT ...; DROP TABLE ...").
- Require confirmation for DELETE/UPDATE without a WHERE clause.
- Mask sensitive columns (passwords, API keys) in query results.
"""

import re

ALLOWED_STATEMENTS = ("select", "insert", "update", "delete")

DANGEROUS_KEYWORDS = (
    "drop",
    "truncate",
    "alter",
    "grant",
    "revoke",
    "create",
    "rename",
)

# Policy 1: MASKING - these columns are visible in results only as ******
SENSITIVE_COLUMNS = ("password", "aadhaar", "api_key", "token", "secret")

# Policy 2: READ-PROTECTION - these columns can never be explicitly read.
# Writing (INSERT/UPDATE) is still allowed.
# Policy 2: READ-PROTECTION - includes spelling variants,
# because blocklists must be resistant to variations (bypass-hardening)
RESTRICTED_READ_COLUMNS = ("aadhaar", "aadhar", "adhaar", "adhar")

# Policy 3: SUPPRESSION - these columns are removed from results entirely
SUPPRESSED_COLUMNS = ("aadhaar", "aadhar", "adhaar", "adhar")

def validate_query(query: str) -> tuple[bool, str]:
    """Validate a generated query.

    Returns (is_valid, reason). reason is empty when valid.
    """
    stripped = query.strip().rstrip(";").strip()

    if not stripped:
        return False, "Empty query generated."

    # Single statement only
    if ";" in stripped:
        return False, "Multiple SQL statements are not allowed."

    lowered = stripped.lower()

    # Whitelist check
    if not lowered.startswith(ALLOWED_STATEMENTS):
        return False, (
            "Only SELECT, INSERT, UPDATE and DELETE statements are allowed."
        )

    # Dangerous keyword check (word boundaries, not substrings)
    for keyword in DANGEROUS_KEYWORDS:
        if re.search(rf"\b{keyword}\b", lowered):
            return False, f"Blocked dangerous keyword: {keyword.upper()}."

    # Policy: read-protection for restricted columns.
    # Applies only to SELECT - INSERT/UPDATE with these columns is allowed.
    if lowered.startswith("select"):
        for column in RESTRICTED_READ_COLUMNS:
            if re.search(rf"\b{column}\b", lowered):
                return False, (
                    f"Policy violation: column '{column}' "
                    f"cannot be read."
                )

    return True, ""


def needs_confirmation(query: str) -> bool:
    """DELETE or UPDATE without a WHERE clause affects every row -
    ask the user before running it."""
    lowered = query.strip().lower()

    is_mutation = lowered.startswith(("delete", "update"))
    has_where = re.search(r"\bwhere\b", lowered) is not None

    return is_mutation and not has_where


def mask_sensitive_data(columns, rows):
    """Remove suppressed columns and mask sensitive ones in results."""
    masked_rows = []

    for row in rows:
        row_dict = {}
        for col, value in zip(columns, row):
            if col.lower() in SUPPRESSED_COLUMNS:
                continue  # column is dropped from output completely
            if col.lower() in SENSITIVE_COLUMNS:
                row_dict[col] = "******"
            else:
                row_dict[col] = value
        masked_rows.append(row_dict)

    return masked_rows