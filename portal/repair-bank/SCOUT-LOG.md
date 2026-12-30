# Scout Log

Append-only. `portal/scripts/scout_refresh.py` adds a line here
**only** when a refresh found something — new upstream releases,
a changed latest version, flags raised or cleared — or when a run
degraded (SCOUT-DEGRADED: a lookup failed; the bank was left
untouched or partially updated, never broken). A quiet refresh
writes nothing.
