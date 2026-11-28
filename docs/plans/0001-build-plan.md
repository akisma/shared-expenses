# Build plan: shared expense ledger

Implements [spec 0001](../specs/0001-shared-ledger.md). Paused on 2026-11-27, waiting on step 1.

## Where things stand

- Done: `CLAUDE.md`, README, spec with decisions recorded.
- Done: `spikes/monarch_login.py`, a read-only login check. It compiles but **hasn't been run yet** because it needs credentials.
- Done: `.venv` with `monarchmoneycommunity` 1.7.1, the maintained fork of the unofficial `monarchmoney`. It uses `api.monarch.com` and supports TOTP MFA. The venv is local only; recreate it with `python3 -m venv .venv && .venv/bin/pip install monarchmoneycommunity`.

## Steps

Each step ends with a check. Don't start the next one until it passes.

### 1. Jess: Monarch setup (manual, ~5 min)
- Create the tag `Split`. Add rules for Groceries, Restaurants and Household that apply it.
- Turn on authenticator-app MFA and copy the **secret key** (the text version of the QR code). If MFA is already on, set it up again to see the key. If you log in with Google, set a Monarch password first.
- Store the credentials in Keychain, from your own terminal:
  ```
  security add-generic-password -s shared-expenses -a MONARCH_EMAIL -w
  security add-generic-password -s shared-expenses -a MONARCH_PASSWORD -w
  security add-generic-password -s shared-expenses -a MONARCH_MFA_SECRET -w
  ```
- Optional: add Travel/Rideshare to the auto-tag rules if trips are usually shared. Otherwise tag them by hand.

**Check:** `.venv/bin/python spikes/monarch_login.py` prints `login: ok`, a tag list that includes `Split`, and a transaction count.

### 2. CI login spike
Run the same script in a manual GitHub Actions workflow, with the credentials as repo secrets.
**Check:** login succeeds from CI. If it raises `CaptchaRequiredException` or fails some other way, switch the scheduler to launchd on Jess's Mac and record the decision in the spec.

### 3. Sheet + Kathy's form
Create the Google Sheet with tabs Jess / Kathy / Payments / Summary, plus the balance formula from the spec. Create a Google Form that appends to the Kathy tab. Share both with Kathy. Seed November: Jess's 11 items, Kathy's 8 plus "Sheets" with the amount blank, and Kathy's $1,000 payment.
**Check:** Summary shows Jess owes Kathy **$412.68**. A test form submission lands in the Kathy tab and moves the balance.

### 4. Importer (TDD)
Python module that fetches posted `Split` transactions from the last 14 days and appends only new Monarch IDs to the Jess tab, with Shared? checked. Write the tests first: dedupe on rerun, refunds, split transactions, pending excluded, empty week, failure leaves the sheet untouched. The tests use fakes and never call real Monarch or the real sheet.
**Check:** the full test suite passes. A run against a scratch copy of the sheet appends the expected rows, and a second run appends nothing.

### 5. Schedule + weekly email
Run the importer weekly on Monday morning (GitHub Actions cron, or launchd per step 2). An Apps Script trigger on the Sheet emails Jess: "N new, $X, review →" with the link, or a failure notice.
**Check:** one real scheduled run lands rows and the email arrives.

### 6. Cut over
Stop using the Apple Note. Kathy adds hers through the form, and Jess reviews the weekly email.
