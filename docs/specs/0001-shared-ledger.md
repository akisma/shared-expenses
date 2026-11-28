# Spec 0001: Shared expense ledger

**Status:** draft. Open questions are at the bottom.

## Problem

Jess and Kathy split shared costs 50/50. Today each person types their shared expenses into their own list in a shared Apple Note. About twice a month they add up both lists, and whoever spent less pays the other.

It breaks down on Jess's side. The final amount (tips, holds) often isn't known at purchase time, things get forgotten, and the list falls weeks behind. Kathy wants to know where she stands at least twice a month.

Constraint: Jess puts all spending on one airline card for status, so a dedicated "shared" card isn't an option.

## Goals

1. Jess's shared expenses show up without Jess typing them. Jess reviews only the exceptions.
2. Kathy can add hers quickly from her phone.
3. Both see one always-current number: who owes whom, and how much.
4. Settling up is just recording a payment. There's no monthly reset and no hand arithmetic.

**Out of scope:** the fixed items at the top of the old note (mortgage/HOA/internet, Spotify), which aren't part of the tally. Also out of scope: writing anything back to Monarch, and splits other than 50/50.

## Design

### The ledger: one Google Sheet, shared with Kathy

The tabs mirror the old note, so it looks familiar:

| Tab | Written by | Columns |
|---|---|---|
| **Jess** | weekly job (appends only) | Date · Merchant · Category · Amount · Shared? (checkbox) · Monarch ID (hidden) |
| **Kathy** | Kathy, via a form or by typing directly | Date · What · Amount |
| **Payments** | either person | Date · From · To · Amount · Note |
| **Summary** | formulas only | totals and balance (below) |

### Balance math (running, never reset)

```
J = sum of Jess's rows where Shared? is checked
K = sum of Kathy's rows
P = net payments Kathy → Jess (Kathy→Jess positive, Jess→Kathy negative)

Kathy owes Jess = (J − K) / 2 − P      (negative means Jess owes Kathy)
```

Each person's fair share is half the combined total, so the lower spender pays **half the difference**. Check with the old note: Jess spends $2,005.00 and Kathy $830.36, so Kathy owes $587.32. These are the November lists, leaving out "Paid 1000" and "430.18". Settling up means adding a Payments row, and the balance returns to about $0.

The Summary tab also shows totals for the current period, so the twice-monthly check-in still works.

### Jess's side: Monarch → Sheet, weekly

1. **Monarch rules** (one-time manual setup in the Monarch app) auto-tag transactions in shared categories with `Split`. Candidates: Groceries, Restaurants, Rideshare/Travel, Household, Pets, Utilities. Jess confirms the list.
2. **Weekly job** (Monday morning):
   - logs in to Monarch through the unofficial `monarchmoney` API, **read-only**
   - fetches **posted** transactions tagged `Split` from the last 14 days. The overlap catches transactions that posted late.
   - skips any Monarch ID already in the Jess tab (idempotent)
   - appends new rows with **Shared? checked**
3. **Weekly email** to Jess: "N new expenses, $X. Uncheck any that aren't shared →" plus the sheet link. Jess unchecks the exceptions, and the balance updates.

Nothing is ever written to Monarch. An unchecked row stays in the sheet as a record that it was reviewed, and it doesn't count toward the balance.

### Kathy's side

Recommended: a **Google Form** (What · Amount · Date, defaulting to today) saved to her home screen. It appends to the Kathy tab. She can also open the sheet and type a row directly, or fix one later, for example when an amount isn't known yet.

### Edge cases

- **Refunds/returns** come in from Monarch as negative amounts and reduce J. That's correct when the original purchase was shared.
- **Pending → posted:** only posted transactions are imported, so the amount is already final.
- **Monarch split transactions:** import each split line that carries the `Split` tag.
- **Job fails** (login expired, API change): the email says it failed. It never writes a partial batch silently.
- **Kathy's expense isn't final yet** (like "Sheets" in the old note, with no amount): she leaves Amount blank. Blank rows count as $0 and are highlighted until filled in.

## Open questions

1. **Where the job runs.**
   - (a) GitHub Actions weekly cron: free, doesn't depend on the laptop being awake, credentials stored in repo secrets.
   - (b) launchd on Jess's Mac: simplest, but it skips runs while the Mac sleeps.

   Recommend (a), provided a Monarch login with MFA works headless from CI. That needs to be checked first.
2. **Who sends the email.** Recommend a small Apps Script trigger on the Sheet that emails from Jess's Gmail. That means no SMTP setup in the job.
3. **Exact category list** for the Monarch `Split` rules.
4. **Settlement rule:** confirm the lower spender pays *half* the difference, not the full difference.
5. **Old note oddities:** what were "Paid 1000" in Jess's list and the unlabeled "430.18" in Kathy's? This affects whether to seed an opening balance.
6. **Should Kathy see Jess's unreviewed rows?** Default: yes, visible right away. Rows get unchecked within the week.
