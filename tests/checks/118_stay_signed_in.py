TITLE = "Remember me keeps you signed in: opening the app after your login has expired renews it once (the server accepts each renewal key only once) and goes straight into the vault"
# Owner, 12 Dec 2026 02:32: "Remember me while I'm on the app still logs me out every time I swiped away".
import json


def run(w):
    ph = w.bench.phone("stayin")
    pg = ph.go("hub.html#none", 800)
    pg.evaluate("const a = JSON.parse(localStorage.getItem('cv.auth')); a.expires_at = Math.floor(Date.now()/1000) - 100; a.refresh_token = 'old-key'; localStorage.setItem('cv.auth', JSON.stringify(a)); localStorage.setItem('cv.remember', '1')")
    tok = pg.evaluate("JSON.parse(localStorage.getItem('cv.auth')).access_token")
    used = {"n": 0}
    def renew(route, req):
        body = json.loads(req.post_data or "{}")
        if body.get("refresh_token") == "old-key" and used["n"] == 0:
            used["n"] += 1
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"access_token": tok, "refresh_token": "new-key", "expires_in": 3600}))
        else:
            used["n"] += 1
            route.fulfill(status=400, content_type="application/json", body='{"error":"invalid_grant","error_description":"Invalid Refresh Token: Already Used"}')
    ph.ctx.route("**/auth/v1/token*", renew)
    pg = ph.go("case.html", 6000)
    auth = pg.evaluate("localStorage.getItem('cv.auth')")
    assert auth and "new-key" in auth, "the renewed login wasn't kept (the app threw the login away): " + str(auth)[:80]
    assert pg.evaluate("document.getElementById('gate').hidden"), "a remembered phone with an expired login was sent to the log-in page"
    assert used["n"] == 1, "the login was renewed %d times at once (the server only accepts one)" % used["n"]
