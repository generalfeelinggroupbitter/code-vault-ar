TITLE = "A saved slab whose holo came from the web or the era rule switches to the database's holo once the database has one (Japanese Rocket Dark Gyarados: galaxy stars, not cosmos circles)"
# Owner, 9 Dec 2026 17:26, on his PSA 9 Japanese Rocket Gang Dark Gyarados: "the holo pattern is not the balls".


def run(w):
    pg = w.alice.go("index.html?go=vault", 4000)
    r = pg.evaluate("""(async () => {
      const foil = { front: { auto: true, resolved: 'web', mode: 1, pattern: 'cosmos', patternIndex: 1, card: [0,0,1,1], layout: 'wotc' } };
      await window.CVResolveFoil(foil, { label: '1997 P.M. JAPANESE ROCKET DARK GYARADOS-HOLO #130 MINT 9', cert: '166370275', key: 'chk073' });
      return foil.front.pattern + '|' + foil.front.resolved; })()""")
    assert r == "galaxy|db", "the saved slab kept its old holo: " + r
