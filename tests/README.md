# The Final Checklist

The owner named this the Final Checklist (3 Dec 2026). It is the permanent set of checks every update must pass.

Every update to the app goes out through `tools/release.sh "what changed"`. It runs:

1. syntax checks on every page and script
2. a check that the cache name in sw.js was bumped, so phones get the new files
3. **every permanent check in `tests/checks/`**
4. only then the commit and push

If any check fails, nothing is released.

## Rules (owner's rule, 3 Dec 2026)

- **Checks are never rewritten.** Each check file is locked in `LOCK.json` by its fingerprint. Editing or deleting a locked check stops the run before anything is tested. Lock entries can only be added, and the lock is compared with the published copy on GitHub, so the lock file can't be quietly edited either.
- **Every bug the owner finds becomes a new check**, numbered after the last one (012, 013 …), and it is locked on the next release.
- **A check must fail on the bug before it counts.** Put the bug back, see the check fail, then fix it and see it pass.
- If the app changes on purpose so an old check no longer applies (for example, a feature is removed), the owner decides. The old check is never edited; it is retired only with the owner's OK, recorded below.

## App rules the checklist protects

- **Market price (owner's rule, 4 Dec 2026, check 013).** One rule, in `market.js`, used by every pointer, the display case, the vault list and Code Base:
  1. the average of the last 5 sales in the slab's exact grade from the last 6 months (fewer than 5: the ones there are);
  2. no sale in that grade in 6 months: priced from the grades around it, using their own 6-month sales;
  3. nothing nearby either: the grade's older sales, shown as an estimate;
  4. a neighbouring grade with sales in the 6 months but none in the last month is moved by its own 6-month trend: its newest sale price × (1 + 1.5 × the % change from its oldest 6-month sale to its newest), so a rise lifts it and a fall lowers it (check 016);
  5. a grade 10 with only a 9 selling nearby: the 9's price × 4 when the grade 10 population is below 20, × 3 when it is 20 or more; no population on file means no multiplier (the 9 stays a floor) (check 016).
  Sold prices only. No page may work out its own market price.
- **Vendor price.** The Market tab has a vendor switch that shows a client 70, 75, 80, 85, 90 or 95% of the market.
- **Market tab, top only (4 Dec 2026, check 015).** The price, the vendor price and the tiles; no "By grade" list. Same in display, AR, vault and Scan & Check.
- **Newest first (4 Dec 2026, check 015).** After a slab is added, the display opens on it.
- **Live tab (4 Dec 2026, check 017).** Never blank: a clear message, the last sold price, eBay / Alt / Goldin links, and a solid panel so the camera never shows through.
- **Sales tab.** A pop report by grader and grade, then recent transactions; tapping a grade lists that grade's sales.

## The world every check runs in

- **alice**, the owner, has:
  - an OLD saved slab (`old1`, Charizard), looked up before the database had its story and population
  - a NEW slab just added (`new1`, Milotic), not looked up yet
- **bob** is alice's friend (they're in each other's crew) and opens her vault from his own phone.
- **newbie** is a brand-new user who isn't signed in.
- Supabase and the scan service are stand-ins (`harness.py`) that keep the real sharing rules. 3D uses a stand-in for three.js, so shaders aren't drawn; what the checks test is which holo each slab gets.

## What the checks can't see (check on the phone after each update)

- haze at the top near the island bar
- the home-screen icon and app name
- how the real camera and AR feel
- what the holo actually looks like

## Running by hand

    python3 tests/run.py            # all checks
    python3 tests/run.py 004 005    # just some

## Retired checks

Listed in `RETIRED.json`. A retired check stays in place, unchanged and locked, but isn't run.

- 009 (deleting a slab): the check itself had a mistake; replaced by 012. Owner's OK, 3 Dec 2026.
