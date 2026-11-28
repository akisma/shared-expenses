"""Spike: can we log in to Monarch headlessly and read Split-tagged transactions?

Read-only. Prints counts and tag names only -- never transaction details,
account names, or balances. Credentials come from the macOS Keychain (or env
vars of the same name, for CI), never from arguments, so they can't land in
shell history or chat logs.

Keychain setup (once):
  security add-generic-password -s shared-expenses -a MONARCH_EMAIL -w
  security add-generic-password -s shared-expenses -a MONARCH_PASSWORD -w
  security add-generic-password -s shared-expenses -a MONARCH_MFA_SECRET -w
"""

import asyncio
import os
import subprocess
from datetime import date, timedelta

from monarchmoney import MonarchMoney

KEYCHAIN_SERVICE = "shared-expenses"


def secret(name: str) -> str:
    if os.environ.get(name):
        return os.environ[name]
    return subprocess.run(
        ["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-a", name, "-w"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()


async def main() -> None:
    mm = MonarchMoney()
    # No session file: each run proves a fresh headless login works, which is what CI will do.
    await mm.login(
        email=secret("MONARCH_EMAIL"),
        password=secret("MONARCH_PASSWORD"),
        mfa_secret_key=secret("MONARCH_MFA_SECRET"),
        use_saved_session=False,
        save_session=False,
    )
    print("login: ok")

    tags = (await mm.get_transaction_tags())["householdTransactionTags"]
    print("tags:", sorted(t["name"] for t in tags))

    split = next((t for t in tags if t["name"].lower() == "split"), None)
    if split is None:
        print("no 'Split' tag yet -- create it in Monarch, then rerun")
        return

    end = date.today()
    start = end - timedelta(days=30)
    txns = await mm.get_transactions(
        limit=500, start_date=start.isoformat(), end_date=end.isoformat(),
        tag_ids=[split["id"]], is_pending=False,
    )
    print(f"posted Split transactions, last 30 days: {txns['allTransactions']['totalCount']}")


asyncio.run(main())
