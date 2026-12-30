# Tick Log

Append-only. `portal/scripts/portal_tick.py` adds a line here **only**
when a tick changes state — a promotion, an unlock, a budget flag, a
newly BLOCKED job. A quiet tick writes nothing. Silence in this file
means the board didn't move, not that the clock stopped.
