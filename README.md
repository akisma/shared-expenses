# shared-expenses

Jess and Kathy split shared expenses 50/50. Until now we tracked them by hand in a shared Apple Note: one list each, added up twice a month, and whoever spent less paid the other.

This project replaces the note with a shared Google Sheet that keeps a running tally:

- **Jess's expenses** come in from Monarch automatically each week. Auto-tag rules there pick out the likely shared ones, and Jess only unchecks the exceptions.
- **Kathy's expenses** get added from her phone in a few seconds each.
- **The balance** ("who owes whom, how much") is always calculated. Nobody adds anything up.

See [`docs/specs/`](docs/specs/) for the design.
