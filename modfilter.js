// CVMod: the community filter (owner, 11 Dec 2026: "a filter when people are being nasty: racism, sexism... we can ban them").
// Blocks hate and harassment in anything posted in Code Base: chat, threads, comments, messages, bios, base names and Code Names.
// The same list runs on the server (supabase/run-next.sql section 14), so it can't be skipped by changing the app.
// It matches whole words after undoing common disguises (l33t letters, dots between letters, repeated letters),
// so normal words that merely contain a bad word (class, Scunthorpe, Dickens, assassin) are never blocked.
(() => {
  // Each entry is matched as a whole word or phrase. Keep it to clear slurs and harassment, not ordinary swearing.
  const WORDS = [
    // racial and ethnic slurs
    "nigger", "nigga", "niggah", "nigguh", "chink", "chinky", "gook", "spic", "spick", "wetback", "beaner", "kike", "kyke",
    "paki", "raghead", "towelhead", "sandnigger", "jigaboo", "porchmonkey", "junglebunny", "zipperhead", "slanteye",
    "golliwog", "wog", "darkie", "sambo", "pickaninny", "redskin", "injun", "gyppo", "chingchong", "keling", "ching chong",
    // homophobic and transphobic slurs
    "faggot", "fag", "fagot", "dyke", "tranny", "shemale", "trannie", "poofter", "batty boy", "battyboy",
    // sexist slurs and sexual harassment
    "cunt", "whore", "slut", "skank", "make me a sandwich", "get back in the kitchen", "send nudes", "rape you", "i will rape",
    // ableist slurs
    "retard", "retarded", "spastic", "spaz", "mongoloid",
    // hate groups and threats
    "heil hitler", "sieg heil", "white power", "gas the jews", "kill yourself", "kys", "go die", "hope you die", "i will kill you",
    "neck yourself", "hang yourself",
  ];
  const LEET = { "0": "o", "1": "i", "!": "i", "|": "i", "3": "e", "4": "a", "@": "a", "5": "s", "$": "s", "7": "t", "+": "t", "8": "b", "9": "g", "€": "e", "£": "l" };
  // lower-case, strip accents, undo l33t, drop dots/stars/dashes inside words, letters only
  const norm = (s) => String(s || "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase()
    .replace(/(?<=[a-z])[0-9!|@$+€£]+(?=[a-z])|(?<=[a-z])[0-9|@$+€£]|[0-9!|@$+€£](?=[a-z])/g, (m) => [...m].map((c) => LEET[c] || c).join(""))
    .replace(/(\w)[.*_\-~'"`]+(?=\w)/g, "$1")
    .replace(/[^a-z]+/g, " ").trim();
  // each word becomes a pattern where every letter may repeat (n+i+g+g+e+r+), so "niiigggger" is caught
  // but a different real word with fewer letters ("Niger", "con") is not
  const pat = (w) => w.split("").map((c) => (c === " " ? " +" : c + "+")).join("");
  const LIST = WORDS.map(norm), RX = LIST.map((w) => [w, new RegExp("(^| )" + pat(w) + "( |$)")]);
  // spaced-out letters ("n i g g e r"): join runs of single letters into one word, then check them too
  const joinSingles = (n) => n.replace(/\b(?:[a-z] ){2,}[a-z]\b/g, (m) => m.replace(/ /g, ""));
  const hit = (n) => { const r = RX.find(([, rx]) => rx.test(n)); return r ? r[0] : null; };
  const bad = (text) => { const n = norm(text); if (!n) return null; return hit(n) || hit(joinSingles(n)); };
  const MSG = "That breaks Code Base's rules (no hate, slurs or harassment), so it wasn't posted.";
  window.CVMod = { bad, norm, MSG, _list: LIST, _pat: pat };
})();
