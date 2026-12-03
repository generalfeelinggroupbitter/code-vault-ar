# Code Vault comps database

Verified sales for graded cards, so the app can show comps the moment a slab is held up to the camera.

- `index.json`: the small lookup table the app loads (one line per card: id, name, label words, certs, grades on file).
- `cards/<id>.json`: every verified sale of one card, all grades together.
- `CARDS.md`: the readable list of every card in the database and every grade: sales on file, or none found.
- `sets.json`: the sets to sweep, oldest first, and which are done.
- `watch.json`: the nightly builder's queue (cards to add next) and history (what was added, when and why).
- `tools/dbtool.py`: add or update cards, rebuild the index, validate, manage the queue. Run it with no arguments for help.

## How cards get in

1. **Your scans.** A slab that isn't in the database goes to the scan inbox; the hourly check verifies it through the signed-in sites and adds it.
2. **The nightly builder** (02:41 Singapore time) checks scans first, then sweeps whole sets from the beginning (`sets.json`: Base Set, Jungle, Fossil and onward), about 40 page visits per site per night. With visits to spare it adds cards from these sources:
   - other grades and versions of cards already in the database (each card file holds every grade, so these come with the same check),
   - Pokémon slabs coming up at Goldin, Heritage and Fanatics auctions,
   - trending Pokémon slabs (big recent sales and price moves in public sales recaps and news),
   - the classic grails list in `watch.json`.

Every sale is read from a page the owner's signed-in browser can see: Alt sold (last 90 days), eBay Seller Hub research (3 years), the owner's own eBay purchases, Goldin and Heritage archives, Fanatics Collect. Pages are read only, at a human pace; nothing is bought, bid on or changed, and bot checks are never bypassed.

**Correcting or removing a sale:** a normal `upsert` only adds sales (it merges with what is on file), so a wrong sale stays. To fix one, write the card with the corrected full sales list and run `python3 db/tools/dbtool.py upsert --replace /tmp/<id>.json`.

**Sold prices only, never listings (owner's rule, 3 Dec 2026).** A comp is what a card actually sold for. Never record an asking price, a live listing, a "Buy it now" that hasn't sold, or a best offer where the page only shows the listing price. On Alt, an eBay "Best offer" row with the shield icon and "Listing Price" under the amount is the asking price, not the sale: skip it unless the accepted price can be confirmed (eBay Seller Hub research). When unsure whether a price was paid, leave it out.

A sale marked `x: "listprice"` is an eBay "Best offer accepted" sale, where eBay shows the asking price, not what was paid. It never counts in the app. The Miner looks it up in eBay Seller Hub research (which shows the real price), replaces the price and removes the mark, or deletes the sale if it can't be confirmed.

**Heritage only counts as searched when its prices are visible.** If the archive shows "Sign in to view price" or "$XXX.XX", don't add Heritage to `searched`; note it in the summary so the owner can sign in again.

**Every card is checked on all five sites, every time.** A card isn't finished until Alt, eBay, Goldin, Heritage and Fanatics Collect have each been searched for it, and `sources` lists only the sites that were searched. Fanatics sold prices are on its Sold Items page, `https://sales-history.fanaticscollect.com/` (type the card in the "Search Sold Items" box); the marketplace pages only show live listings. Lesson from 3 Dec 2026: the Disco Blastoise was built from Heritage and Goldin only and missed four Fanatics sales, including the owner's own CGC 5.5 purchase ($5,880, 25 May 2026). Each card now records `searched` (every site it was searched on, sale found or not). `python3 db/tools/dbtool.py gaps` lists cards not yet searched on all five; the Miner works through that list right after the owner's scans each night, the owner's own vault first.

## How the app matches a slab

1. A known cert number in `certs` wins.
2. Otherwise every word or phrase in `match` must be on the label, and none in `not`; the most specific card wins.
   Keep versions apart with these: the holo Lugia has `match: ["LUGIA", "HOLO", "POP SERIES 5"]`; a non-holo card would have `not: ["HOLO"]`.
3. Sales of a different version are stored with a `"<Version> · "` prefix on the grade, so they never count toward the price.

**Live auctions (3 Dec 2026).** For every card in the owner's vault and every scanned card, each run also records auctions running right now (read the pages only, never bid): `live: [{"site": "eBay", "g": "PSA 10", "bid": 85, "bids": 6, "ends": "2026-12-04T13:20:00Z", "url": "https://..."}]` and `liveAsOf` (when checked, ISO time). Only real auctions with a current bid and an end time: no fixed-price listings, no "best offer" listings. Ended auctions are dropped next run; a live bid is never a comp and never goes in `sales`.

**Every card gets its history and population, not just prices** (owner's rule, 3 Dec 2026). A card isn't finished until it has:
- `story`: 2 to 4 short entries (the set and year, what makes this card or version special, artist or print details, anything notable about its market). Facts only, from pages you saw; no guesses.
- `pop`: the grader's population for each grade, with the PSA 10 (or top grade) count, when a pop report is available.
- `sales` for every grade, as above.
If a card was saved without story or pop (a quick add, or a scan), add them on the next run before moving on. This applies to scans and friends' slabs too: they show in the display case, AR and Scan & Check, so all three need the full picture.
