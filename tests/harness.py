"""Shared test bench for the permanent checks (tests/checks/).

Gives every check: a local web server for the app, a headless phone-sized Chrome,
a fake Supabase that keeps the same sharing rules as the real one, a stand-in for
three.js (3D can't draw here) and a stand-in for the scan service.

Changing this file is allowed (it's the bench, not a check), but every locked
check must still pass afterwards.
"""
import base64, http.server, itertools, json, os, re, socketserver, threading, time
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUB = os.path.join(ROOT, "tests", "stub")
SBURL = "https://wtazmuoonyggaetezkqs.supabase.co"
WORKER = "https://codevault-scans.generalfeelinggroup.workers.dev"
CHROME = os.environ.get("CV_CHROME", "/usr/bin/google-chrome")

# The test slab: the owner's 1st Edition Base Set Charizard, cert 124607198 (has prices, pop, story and foil in db/)
CHARIZARD = {"name": "1999 Pokémon Base Set 1st Edition Charizard #4/102 Holo", "grader": "PSA", "grade": "7", "cert": "124607198",
             "label": "1999 POKEMON GAME CHARIZARD-HOLO 1ST EDITION", "db": "charizard-base-set-1st-edition-holo-4"}
# A friend's slab that is in the database by label words (Milotic, cert 98869850)
MILOTIC = {"name": "2005 Pokémon Dragon Frontiers Milotic Reverse Foil", "grader": "PSA", "grade": "9", "cert": "98869850", "db": "milotic-dragon-frontiers-reverse-foil-5"}


# ---------- web server ----------
class _Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()


class Server:
    def __init__(self):
        socketserver.TCPServer.allow_reuse_address = True
        self.httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), _Quiet)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.base = "http://localhost:%d/" % self.port

    def close(self): self.httpd.shutdown()


# ---------- fake Supabase ----------
def token(uid):
    h = base64.urlsafe_b64encode(b'{"alg":"none"}').decode().rstrip("=")
    p = base64.urlsafe_b64encode(json.dumps({"sub": uid, "exp": int(time.time()) + 3600}).encode()).decode().rstrip("=")
    return h + "." + p + ".x"


class FakeSupabase:
    def __init__(self):
        self.db = {k: [] for k in ["profiles", "slabs", "posts", "people", "follows", "bases", "base_members", "base_keys", "base_messages", "dms", "base_threads", "thread_comments", "thread_votes", "poll_votes", "base_bans"]}
        self.files = {}
        self.ids = itertools.count(1)

    def _who(self, req):
        a = req.headers.get("authorization", "")[7:]
        try: return json.loads(base64.urlsafe_b64decode(a.split(".")[1] + "==").decode())["sub"]
        except Exception: return None

    def _owner(self, b, u): return any(x["id"] == b and x["created_by"] == u for x in self.db["bases"])
    def _mod(self, b, u): return self._owner(b, u) or any(m["base_id"] == b and m["user_id"] == u and m.get("role") == "admin" for m in self.db["base_members"])

    def _member(self, b, u): return any(m["base_id"] == b and m["user_id"] == u for m in self.db["base_members"])

    def _visible(self, t, row, u):
        if t == "follows": return row["follower"] == u or row["followee"] == u
        if t == "bases": return row["visibility"] == "public" or row["created_by"] == u or self._member(row["id"], u)
        if t == "base_members": return self._member(row["base_id"], u) or any(b["id"] == row["base_id"] and b["visibility"] == "public" for b in self.db["bases"])
        if t == "base_keys": return any(b["id"] == row["base_id"] and b["created_by"] == u for b in self.db["bases"])
        if t == "base_messages": return self._member(row["base_id"], u)
        if t == "dms": return row["from_id"] == u or row["to_id"] == u
        if t == "base_bans": return self._mod(row["base_id"], u) or row["user_id"] == u
        if t in ("base_threads", "thread_comments", "thread_votes", "poll_votes"): return self._member(row["base_id"], u) or any(b["id"] == row["base_id"] and b["visibility"] == "public" for b in self.db["bases"])
        return True

    @staticmethod
    def _filter(rows, qs):
        for k, v in qs.items():
            if k in ("select", "order", "limit", "on_conflict", "offset"): continue
            v = v[0]
            if "." not in v: continue
            op, val = v.split(".", 1)
            if op == "eq": rows = [r for r in rows if str(r.get(k)) == val]
            elif op == "neq": rows = [r for r in rows if str(r.get(k)) != val]
            elif op == "gt": rows = [r for r in rows if str(r.get(k, "")) > val]
            elif op == "in": vals = [x.strip('"') for x in val.strip("()").split(",")]; rows = [r for r in rows if str(r.get(k)) in vals]
            elif op == "ilike": pat = val.replace("*", "").replace("%", "").lower(); rows = [r for r in rows if pat in str(r.get(k, "")).lower()]
        return rows

    def handle(self, route, req):
        u = urlparse(req.url); qs = parse_qs(u.query); me = self._who(req); path = u.path; m = req.method
        if path.startswith("/storage/"):
            key = re.sub(r"^/storage/v1/object/(public/|sign/|authenticated/)?", "", path)
            if m in ("POST", "PUT"):
                self.files[key] = (req.post_data_buffer or b"", req.headers.get("content-type", "image/jpeg"))
                return route.fulfill(status=200, body=json.dumps({"Key": key}), headers={"access-control-allow-origin": "*"})
            if key in self.files:
                b, ct = self.files[key]
                return route.fulfill(status=200, body=b, content_type=ct, headers={"access-control-allow-origin": "*"})
            return route.fulfill(status=404, body="{}", headers={"access-control-allow-origin": "*"})
        if path.startswith("/auth/"):
            return route.fulfill(status=200, body=json.dumps({"id": me, "email": "t@example.com"}))
        t = path.split("/rest/v1/")[1].split("?")[0]
        if t == "rpc/join_with_key":
            k = json.loads(req.post_data)["k"]; n = lambda s: re.sub("[^A-Z0-9]", "", s.upper())
            hit = [x for x in self.db["base_keys"] if n(x["key"]) == n(k)]
            if not hit: return route.fulfill(status=200, body="null")
            code = next((p["code"] for p in self.db["people"] if p["user_id"] == me), "")
            if not self._member(hit[0]["base_id"], me): self.db["base_members"].append({"base_id": hit[0]["base_id"], "user_id": me, "code": code})
            return route.fulfill(status=200, body=json.dumps(hit[0]["base_id"]))
        if t == "rpc/redeem_code":   # mirrors supabase section 12
            c = re.sub("[^A-Z0-9-]", "", json.loads(req.post_data)["p_code"].upper()); codes = self.db.setdefault("promo_codes", []); red = self.db.setdefault("code_redemptions", [])
            hit = next((x for x in codes if x["code"] == c and x.get("active", True)), None)
            if not hit: return route.fulfill(status=400, body=json.dumps({"message": "That code isn't valid"}))
            if any(r["code"] == c and r["user_id"] == me for r in red): return route.fulfill(status=400, body=json.dumps({"message": "You've already used this code"}))
            if sum(1 for r in red if r["code"] == c) >= hit.get("max_uses", 1): return route.fulfill(status=400, body=json.dumps({"message": "This code has been used up"}))
            import datetime as _d; until = (_d.datetime.utcnow() + _d.timedelta(days=hit.get("days", 30))).isoformat() + "Z"
            red.append({"code": c, "user_id": me, "plan": hit["plan"], "until": until}); return route.fulfill(status=200, body=json.dumps({"plan": hit["plan"], "until": until}))
        if t == "rpc/my_plan":
            red = [r for r in self.db.setdefault("code_redemptions", []) if r["user_id"] == me]
            return route.fulfill(status=200, body=json.dumps({"plan": red[-1]["plan"], "until": red[-1]["until"]} if red else None))
        if t == "rpc/delete_my_account":   # mirrors supabase section 13: the person and every row of theirs go
            self.db.setdefault("deleted_accounts", []).append(me)
            for tb, rows_ in self.db.items():
                if tb in ("deleted_accounts", "reports"): continue
                rows_[:] = [r for r in rows_ if not (isinstance(r, dict) and me in (r.get("user_id"), r.get("id"), r.get("created_by"), r.get("follower"), r.get("followee"), r.get("from_id"), r.get("to_id")))]
            return route.fulfill(status=200, body="null")
        if t.startswith("rpc/"): return route.fulfill(status=200, body="null")
        rows = self.db.setdefault(t, [])
        if t in ("profiles", "slabs", "posts"):
            return route.fulfill(status=200 if m == "GET" else 201, body="[]" if m == "GET" else "")
        if m == "GET":
            out = [r for r in self._filter(rows, qs) if self._visible(t, r, me)]
            o = qs.get("order", [""])[0]
            if o:
                key, dirn = (o.split(".") + ["asc"])[:2]
                out = sorted(out, key=lambda r: str(r.get(key) or ""), reverse=dirn == "desc")
            if "limit" in qs: out = out[:int(qs["limit"][0])]
            return route.fulfill(status=200, body=json.dumps(out))
        if m == "POST":
            body = json.loads(req.post_data); body = body if isinstance(body, list) else [body]; ret = []
            for r in body:
                if t == "people":
                    if r.get("user_id") != me: return route.fulfill(status=403, body="policy")
                    ex = [p for p in rows if p["user_id"] == r["user_id"]]
                    if ex: ex[0].update(r); ret.append(ex[0]); continue
                    r.setdefault("slabs", 0); r.setdefault("thumbs", []); r.setdefault("showcase", [])
                if t == "follows":
                    if r["follower"] != me: return route.fulfill(status=403, body="policy")
                    if any(f["follower"] == r["follower"] and f["followee"] == r["followee"] for f in rows): continue
                if t == "base_bans":
                    if not self._mod(r["base_id"], me) or self._owner(r["base_id"], r["user_id"]): return route.fulfill(status=403, body="policy")
                    if any(x["base_id"] == r["base_id"] and x["user_id"] == r["user_id"] for x in rows): continue
                if t == "base_members":
                    if any(x["base_id"] == r["base_id"] and x["user_id"] == me for x in self.db.get("base_bans", [])): return route.fulfill(status=403, body="policy")
                    b = next(b for b in self.db["bases"] if b["id"] == r["base_id"])
                    if r["user_id"] != me or not (b["visibility"] == "public" or b["created_by"] == me): return route.fulfill(status=403, body="policy")
                    if self._member(r["base_id"], me): continue
                if t == "base_messages":
                    if not self._member(r["base_id"], me): return route.fulfill(status=403, body="policy")
                    r["id"] = next(self.ids); r["at"] = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
                if t in ("base_threads", "thread_comments", "thread_votes", "poll_votes"):
                    if r.get("user_id") != me or not self._member(r["base_id"], me): return route.fulfill(status=403, body="policy")
                    if t == "base_threads" and r.get("kind") == "poll" and not any(b["id"] == r["base_id"] and b["created_by"] == me for b in self.db["bases"]): return route.fulfill(status=403, body="policy")
                    if t == "base_threads": r.setdefault("kind", "post"); r.setdefault("options", [])
                    if t in ("thread_votes", "poll_votes") and any(v["thread_id"] == r["thread_id"] and v["user_id"] == me for v in rows): continue
                    if t not in ("thread_votes", "poll_votes"): r["id"] = next(self.ids); r["at"] = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
                if t == "dms":
                    to = next(p for p in self.db["people"] if p["user_id"] == r["to_id"])
                    ok = to.get("dm") == "everyone" or (to.get("dm") == "crew" and any(f["follower"] == r["to_id"] and f["followee"] == me for f in self.db["follows"]))
                    if not ok: return route.fulfill(status=403, body="new row violates row-level security policy")
                    r["id"] = next(self.ids); r["at"] = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
                if t == "bases": r.setdefault("theme", ""); r["created_at"] = time.time()
                rows.append(r); ret.append(r)
            return route.fulfill(status=201, body=json.dumps(ret) if "representation" in req.headers.get("prefer", "") else "")
        if m == "PATCH":
            body = json.loads(req.post_data)
            for r in self._filter(rows, qs):
                if t in ("base_threads", "thread_comments") and r.get("user_id") != me: return route.fulfill(status=403, body="policy")
                if t == "base_members" and not self._owner(r["base_id"], me): return route.fulfill(status=403, body="policy")
                r.update(body)
            return route.fulfill(status=204, body="")
        if m == "DELETE":
            dead = self._filter(rows, qs)
            for r in dead:
                if t in ("base_threads", "thread_comments") and r.get("user_id") != me and not self._mod(r["base_id"], me): return route.fulfill(status=403, body="policy")
                if t == "base_members" and r["user_id"] != me and (not self._mod(r["base_id"], me) or self._owner(r["base_id"], r["user_id"]) or (r.get("role") == "admin" and not self._owner(r["base_id"], me))): return route.fulfill(status=403, body="policy")
                if t == "base_bans" and not self._mod(r["base_id"], me): return route.fulfill(status=403, body="policy")
            self.db[t] = [r for r in rows if r not in dead]
            return route.fulfill(status=204, body="")
        return route.fulfill(status=405, body="")

    def person(self, code): return next((p for p in self.db["people"] if p["code"] == code), None)


# ---------- stand-in for the scan service ----------
class FakeWorker:
    """Replies like the scan service; `reads` holds what /read returns (a label), counts calls."""
    def __init__(self):
        self.calls = []; self.read_label = None

    def handle(self, route, req):
        path = urlparse(req.url).path; self.calls.append(path)
        h = {"access-control-allow-origin": "*"}
        if path == "/read":
            if getattr(self, "read_labels", None): return route.fulfill(status=200, body=json.dumps(self.read_labels[(self.calls.count("/read") - 1) % len(self.read_labels)]), content_type="application/json", headers=h)   # 21 Dec: one label per call, in turn
            if self.read_label: return route.fulfill(status=200, body=json.dumps(self.read_label), content_type="application/json", headers=h)
            return route.fulfill(status=200, body=json.dumps({"text": ""}), content_type="application/json", headers=h)
        if path == "/usage": return route.fulfill(status=200, body='{"used":0}', content_type="application/json", headers=h)
        if path in ("/queue", "/scan"): return route.fulfill(status=200, body='{"ok":true}', content_type="application/json", headers=h)
        return route.fulfill(status=404, body="no", headers=h)   # /check and /foil: offline, so the database has to carry it


# ---------- the bench ----------
class Bench:
    def __init__(self, playwright):
        self.server = Server(); self.base = self.server.base
        self.sb = FakeSupabase(); self.worker = FakeWorker()
        self.browser = playwright.chromium.launch(executable_path=CHROME, args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        self.phones = []

    def close(self):
        try: self.browser.close()
        finally: self.server.close()

    def phone(self, code="owner", uid=None, owner=False, signed_in=True, dm="everyone", dpr=1):
        """A fresh phone (own storage). Returns a Phone."""
        ctx = self.browser.new_context(viewport={"width": 393, "height": 852}, device_scale_factor=dpr, is_mobile=True, has_touch=True,
                                       permissions=["camera"], service_workers="block")
        um = open(os.path.join(STUB, "three.module.js")).read(); uu = open(os.path.join(STUB, "three.umd.js")).read()
        def three(route, req):
            body = uu if req.url.endswith("three.min.js") or "/build/three.js" in req.url else um
            route.fulfill(status=200, content_type="application/javascript", body=body)
        ctx.route("https://cdn.jsdelivr.net/npm/three@*/**", three)
        ctx.route("https://unpkg.com/three@*/**", three)
        # 19 Dec 2026: the app is free for everyone for now (config.js CV_ALL_FREE). The plan checks keep testing the plans exactly as
        # they were, so the test phones see the app with plans on; check 225 turns this off to test the free-for-everyone app.
        ctx.add_init_script("window.__CV_TEST_PLANS = true;")
        ctx.route(SBURL + "/**", self.sb.handle)
        ctx.route(WORKER + "/**", self.worker.handle)
        ph = Phone(self, ctx, code, uid or (code[:8].ljust(8, "0") + "-0000-0000-0000-000000000000"), owner, signed_in, dm)
        self.phones.append(ph); return ph


class Phone:
    def __init__(self, bench, ctx, code, uid, owner, signed_in, dm):
        self.bench, self.ctx, self.code, self.uid = bench, ctx, code, uid
        self.page = ctx.new_page(); self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)[:200]))
        self.page.goto(bench.base + "hub.html#none"); self.page.wait_for_timeout(300)
        self.page.evaluate("""([t,c,dm,owner,signed,u])=>{ localStorage.clear();
            if (signed) localStorage.setItem('cv.auth', JSON.stringify({access_token:t, refresh_token:'r', expires_at:Math.floor(Date.now()/1000)+3600, user:{id:'x'}}));
            localStorage.setItem('cv.social.me', JSON.stringify({code:c, onboarded:true, visibility:'public', dm:dm, bio:'hi from '+c}));
            if (owner) localStorage.setItem('cv.owner','1');
            if (signed && u) localStorage.setItem('cv.data.owner', u); }""", [token(uid), code, dm, owner, signed_in, uid])
        self.page.goto("about:blank")

    def go(self, path, wait=2500):
        self.page.goto("about:blank"); self.page.goto(self.bench.base + path); self.page.wait_for_timeout(wait); return self.page

    def add_slab(self, sid, slab, info=None, photo="/slabs/dark-charizard-front.jpg"):
        """Put a slab in this phone's vault the way 'Add a slab' saves it.
        info=None -> a NEW slab (nothing looked up yet). info={...} -> an OLD saved slab with that saved data."""
        self.page.goto(self.bench.base + "tests/blank.html"); self.page.wait_for_timeout(400)
        self.page.evaluate("""async ([sid,slab,info,photo]) => { const bl = await (await fetch(photo)).blob();
            const rec = { id: sid, name: slab.name, front: bl, back: bl, created: Date.now(),
              info: info ? { grader: slab.grader, grade: slab.grade, cert: slab.cert, ...info } : { grader: slab.grader, grade: slab.grade, cert: slab.cert } };
            if (slab.cert) rec.cert = slab.cert;
            await new Promise((ok, bad) => { const r = indexedDB.open('codevault-ar', 1);
              r.onupgradeneeded = () => r.result.createObjectStore('slabs', { keyPath: 'id' });
              r.onsuccess = () => { const t = r.result.transaction('slabs', 'readwrite'); t.objectStore('slabs').put(rec); t.oncomplete = ok; t.onerror = bad; }; }); }""",
            [sid, slab, info, photo])
        self.page.goto("about:blank")

    def saved(self, sid):
        """The slab as saved on this phone (without photos)."""
        self.page.goto(self.bench.base + "tests/blank.html"); self.page.wait_for_timeout(300)
        return self.page.evaluate("""(sid) => new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1);
            r.onsuccess = () => { const q = r.result.transaction('slabs').objectStore('slabs').get(sid);
              q.onsuccess = () => { const s = q.result; if (!s) return ok(null); const o = {...s}; delete o.front; delete o.back; delete o.thumb; ok(JSON.parse(JSON.stringify(o))); }; }; })""", sid)

    def text(self, sel="body"):
        el = self.page.query_selector(sel); return el.inner_text() if el else ""


# ---------- what the comps database says about a slab ----------
def db_card(cert, card_id=None):
    if card_id: return json.load(open(os.path.join(ROOT, "db", "cards", card_id + ".json")))
    idx = json.load(open(os.path.join(ROOT, "db", "index.json")))
    cards = idx if isinstance(idx, list) else idx.get("cards", [])
    hit = next((c for c in cards if cert in (c.get("c") or {})), None)
    if not hit: return None
    return json.load(open(os.path.join(ROOT, "db", "cards", hit["id"] + ".json")))


def strip_mask(f):
    if not isinstance(f, dict): return f
    return {k: (strip_mask(v) if isinstance(v, dict) and k in ("front", "back") else v) for k, v in f.items() if k != "mask"}


# ---------- the standard world every check runs in ----------
class World:
    """alice: the owner, with
         'old1' = Charizard saved BEFORE the database had its story/pop (only an old price saved)
         'new1' = Milotic just added, nothing looked up yet
       bob: alice's friend (they follow each other), sees alice's vault from his own phone."""
    OLD = "old1"; NEW = "new1"

    def __init__(self, playwright):
        self.bench = Bench(playwright)
        self.alice = self.bench.phone("alice", uid="aaaaaaaa-0000-0000-0000-00000000000a", owner=True)
        self.bob = self.bench.phone("bob", uid="bbbbbbbb-0000-0000-0000-00000000000b")
        # exactly what the phone kept when the slab was looked up before the Historian/Miner added story and population:
        # same name, same prices date, same sales as the database has now, but no story, pop or note
        c = db_card(CHARIZARD["cert"], CHARIZARD["db"])
        self.alice.add_slab(self.OLD, {**CHARIZARD, "name": c["name"]}, {"verified": c.get("asOf"), "asOf": c.get("asOf"), "source": "Alt · eBay · Goldin · Fanatics · Heritage",
                                                  "sales": c.get("sales") or [], "pending": False, "estimate": False})
        self.alice.add_slab(self.NEW, MILOTIC, None)
        self.slabs = {self.OLD: CHARIZARD, self.NEW: MILOTIC}
        # both sign in to Code Base, alice's vault goes up, they add each other to their crews
        self.alice.go("hub.html#base", 3000); self.bob.go("hub.html#base", 3000)
        sb = self.bench.sb
        for a, b in (("aaaaaaaa-0000-0000-0000-00000000000a", "bbbbbbbb-0000-0000-0000-00000000000b"), ("bbbbbbbb-0000-0000-0000-00000000000b", "aaaaaaaa-0000-0000-0000-00000000000a")):
            if not any(f["follower"] == a and f["followee"] == b for f in sb.db["follows"]): sb.db["follows"].append({"follower": a, "followee": b})
        self.wait_published()

    def wait_published(self, ids=None, timeout=20000):
        ids = ids or [self.OLD, self.NEW]; t = 0
        while t < timeout:
            p = self.bench.sb.person("alice")
            if p and all(any(s.get("id") == i for s in p.get("showcase", [])) for i in ids): return True
            self.alice.page.wait_for_timeout(1000); t += 1000
        return False

    def expect(self, sid):
        s = self.slabs[sid]; c = db_card(s["cert"], s.get("db")) or {}
        return {"story": len(c.get("story") or []), "pop": len(c.get("pop") or []), "foil": (c.get("foil") or {}).get("pattern"), "card": c}

    def close(self): self.bench.close()
