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

**Buyer's premium (owner's rule, 4 Dec 2026).** On auction-house sales (Goldin, Heritage, Fanatics Collect, and any other house that charges one) the price saved in `usd` is the FINAL amount the buyer paid: the hammer price plus the buyer's premium. That total is the comp. Use the "total", "with buyer's premium" or "final price" the lot page shows. If a page shows only the hammer price, add the house's premium, read from that house's own current terms page in the same run (rates differ by house, auction and date; never guess a rate), and put the rate in the sale's note (e.g. `"x": ""` stays empty; add `"prem": 20` meaning 20 percent was added). eBay and Alt sale prices are already final: add nothing. Never add premium twice: if the page already shows the total, save it as is. This applies to every sale the Miners save from now on; sales already on file are not re-checked unless a card is being refreshed anyway, and then its auction-house sales are corrected as the card is saved.

**Who does what** (owner's decision, 3 Dec 2026, 17:10): the **Miner** (night, morning and evening runs) and the **Scan checker** gather PRICES and POPULATION only, and never write or change `story`. Card history (`story`) is written by the **Historian**, a separate task that runs every hour until every card has one and then picks up each new card within the hour. So when you save a card, leave `story` as it is (empty for a new card).

**Every card gets its history and population, not just prices** (owner's rule, 3 Dec 2026). A card isn't finished until it has:
- `story` (written by the Historian, not the Miner): 2 to 4 short entries (the set and year, what makes this card or version special, artist or print details, anything notable about its market). Facts only; no guesses.
- `pop`: the grader's population for each grade, with the PSA 10 (or top grade) count, when a pop report is available.
- `sales` for every grade, as above.
If a card was saved without story or pop (a quick add, or a scan), add them on the next run before moving on. This applies to scans and friends' slabs too: they show in the display case, AR and Scan & Check, so all three need the full picture.

## Every scanned slab: the full standard (owner's rule, 3 Dec 2026)

Every slab that is scanned (the owner's, or a friend's) gets the same full check the Milotic δ #5 Reverse Foil got on 3 Dec 2026 (`db/cards/milotic-dragon-frontiers-reverse-foil-5.json` is the model). Everything below ends up in the card file, and the vault, display case, AR and Scan & Check all read it from there.

1. **Start from what is already there.** Run `dbtool.py find "<label>" --cert <cert>` and `ls db/cards | grep <name>`. A quick add or placeholder may already exist (an estimate, PriceCharting sales, a story). Build on it: keep its story, merge its pop, and replace sales that weren't seen on the five sites with the verified ones (`upsert --replace`).
2. **Exact card and version first.** The PSA label wording is the key (e.g. `MILOTIC-REV.FOIL` vs `MILOTIC-HOLO`). Sister versions (regular holo vs reverse foil, 1st Edition, Shadowless, Japanese, Italian, signed, miscut or error) are different cards: their sales never go on this card.
3. **All five sites, every grade.**
   - Alt sold: `<card> <version>` sorted newest. The list is virtual, so scroll through it and read page 2.
   - eBay Seller Hub research, 3 years: `<card> <version> psa`, paging with `offset=50, 100, …` until the rows run out, then `<card> cgc`. Alt only covers 90 days, so eBay gives the 3-year history.
   - Goldin sold, Heritage archive (it only counts when prices are visible), and Fanatics Collect Sold Items (press "See more" until the dates go back 3 years).
4. **Confirm the top sale.** Open the Alt item page of the highest sale. It shows the title, bids, the PSA/BGS/CGC population and recent transactions. Use it to confirm the version and to fill `pop`.
5. **Clean rows only.**
   - Leave out: "Listing Price" best offers, titles where the grader or version is unclear (e.g. "PSA / CGC 9.5", "Holo" on a reverse-holo search), glitch prices (e.g. a $3.25 raw), miscuts and errors, and group lots.
   - Mark a damaged slab in `v`, and prefix signed copies with `Signed · `.
   - Grades are written like this: `CGC Pristine 10`, `CGC Authentic`, and `Raw` with the condition (LP, MP, NM…) in `v`.
6. **No double counting.** The same grade, within 2 days and within 2% of the price, is one sale. Keep the original site's row (Goldin, Fanatics, eBay) over Alt's copy of it.
7. **120-sale cap.** The tool keeps the newest 120 sales. When there are more, keep every top-grade sale, then the newest sales of each grade evenly, so no grade drops out. Trim Raw first. Save with `upsert --replace`.
8. **Story, note, pop on every card.**
   - `story`: keep or write the set, card and artist entries, and add a `"<year>"` entry on its market. It covers how the top grade's price moved (with dates and sites), the record sale, scarcity (pop of the top grade against the next grade), and what the sister version sells for.
   - `note`: how to tell it from its sister version, older label wordings, anything odd (a damaged slab sale, an outlier kept but left out of the price), and where the pop came from.
   - `pop`: from the Alt item page or the grader's report, with the date.
9. **The slab's cert goes in `certs`** (`"98869850": "PSA 10"`). Test with `dbtool.py find` three ways: the label text, the cert, and the sister version's label, which must NOT match.
10. **Live auctions** as above. Then `validate`, commit and push. The vault picks it up within 5 minutes.

## Holo foil for every card (owner's rule, 3 Dec 2026)
Every slab's holo is settled in this order, before it is shown:
1. **Identify the exact card** (cert, else the label's words matched to a card here; version matters: 1st Edition, Shadowless, Unlimited, reverse, promo, test print).
2. **Use the foil recorded for that exact card** in its card file, `foil`, which was looked up on the internet.
3. If the card isn't here yet, the app looks its foil up on the internet right away (scan service `/foil`).
4. Only then does the set's era decide.

`foil` = `{"pattern": key, "area": "art|reverse|whole|none", "source": "URL", "why": "one sentence"}`. Keys: classic, cosmos, cracked_ice, rainbow_sheen, galaxy, reverse_sheen, fireworks, crosshatch, etched, rainbow_rare, gold, swirl, sparkle, disco, spectratech, confetti, tinsel, sheen, water_web, line, mirage. `area` is where the foil sits: the art box (a normal holo), the body but not the art (reverse), edge to edge (full art, etched, rainbow, gold), or none.
The **Holo finder** fills `foil` for every card from the internet (Bulbapedia set and card pages, PSA card facts, PriceCharting, TCGplayer, collector guides), never by guessing. The Miner and Scan checker leave `foil` as it is.


## TEST PRINTS AND OBSCURE CARDS (owner, 6 Dec 2026)
Two sets at the end of db/sets.json, "Test prints and trial cards" and "Obscure and oddball cards", are for the comps that are hardest to find. Rules for these two sets only:
- Keep EVERY real sale, at any price and any grade. The $50 rule and the English non-holo rule do not apply.
- Set `"why": "test-print"` (or `"obscure"`) on each card file; dbtool then never skips it.
- Search by words on the slab ("test print", "trial", "proof", "prototype", "sample", "error", "miscut", "staff", "trophy", "promo") on eBay, Alt, Goldin, Heritage and Fanatics, then save one card file per exact version.
- Few sales is normal. Do not drop a sale for looking high; add a note instead (see the owner rule in the Miner prompt).
