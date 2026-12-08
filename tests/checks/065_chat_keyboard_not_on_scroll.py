TITLE = "Code Base: scrolling past the message bar never pops up the keyboard; a real tap on it still does"
# Owner, 9 Dec 2026 03:12 (screenshot): "The message bar shows up when I scroll I don't want that".


def run(w):
    pg = w.bob.go("hub.html#base", 4000)
    r = pg.evaluate("""() => {
      if (typeof codeKeys !== 'function') return 'codeKeys missing';
      const inp = document.createElement('input'); inp.placeholder = 'Message'; document.body.append(inp); codeKeys(inp, () => {});
      const touch = (type, x, y) => { const t = new Touch({ identifier: 1, target: inp, clientX: x, clientY: y });
        inp.dispatchEvent(new TouchEvent(type, { bubbles: true, cancelable: true, touches: type === 'touchend' ? [] : [t], changedTouches: [t] })); };
      touch('touchstart', 100, 400); touch('touchend', 100, 320);   // a scroll: the finger moved 80px
      const afterScroll = !!document.querySelector('.ckb');
      touch('touchstart', 100, 400); touch('touchend', 101, 401);   // a tap
      const afterTap = !!document.querySelector('.ckb');
      return JSON.stringify({ afterScroll, afterTap });
    }""")
    assert r.startswith("{"), r
    import json; v = json.loads(r)
    assert not v["afterScroll"], "a scroll that ended on the message bar opened the keyboard"
    assert v["afterTap"], "a tap on the message bar no longer opens the keyboard"
