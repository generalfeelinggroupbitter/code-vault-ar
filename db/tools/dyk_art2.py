# Story drawings for the Did you know? posts added on 8 Dec 2026 (house style: 8-bit, never the Pokémon itself).
# Each kind draws inside the 110x130 box at X=215, Y=180, like the kinds in dyk_art.py.
X, Y = 215, 180
K = "#1a1a1a"; P = "#f5f5f0"


def R(x, y, w, h, f): return f'<rect x="{X+x}" y="{Y+y}" width="{w}" height="{h}" fill="{f}"/>'


def T(x, y, txt, f, size=10, bold=True):
    fw = 'font-weight="700" ' if bold else ""
    return f'<text x="{X+x}" y="{Y+y}" text-anchor="middle" font-family="monospace" {fw}font-size="{size}" fill="{f}">{txt}</text>'


def card(x=20, y=5, w=70, h=100, fill=P):
    return R(x, y, w, h, K) + R(x+4, y+4, w-8, h-8, fill)


def tv(a):
    s = R(30, 0, 4, 18, K) + R(76, 0, 4, 18, K) + R(5, 18, 100, 80, K)
    s += "".join(R(12+i*10, 25, 10, 58, "#e80012" if i % 2 == 0 else "#1c7ed6") for i in range(8))
    return s + R(20, 98, 10, 12, K) + R(80, 98, 10, 12, K) + R(0, 110, 110, 14, K) + T(55, 121, "AIRED ONCE", "#ffd43b")


def glove(a):
    r = "#e03131"; d = "#a51d1d"
    s = R(20, 15, 60, 60, r) + R(15, 25, 10, 40, r) + R(75, 25, 10, 35, d) + R(10, 35, 15, 25, d) + R(30, 22, 30, 6, "#ff8787")
    return s + R(25, 75, 50, 30, P) + R(25, 85, 50, 4, "#ced4da") + R(30, 105, 40, 20, P)


def flip(word, back):
    def f(a):
        s = R(0, 15, 110, 34, K) + T(55, 40, word, "#ffffff", 20)
        s += R(50, 55, 10, 18, a) + R(40, 66, 30, 6, a) + R(46, 72, 18, 6, a)
        return s + R(0, 85, 110, 34, a) + T(55, 110, back, K, 20)
    return f


def jar(a):
    g = "#a5d8ff"
    s = R(25, 10, 60, 12, "#8a4a10") + R(20, 22, 70, 100, K) + R(25, 27, 60, 90, g) + R(30, 32, 8, 70, "#d0ebff")
    bugs = [(45, 50), (65, 70), (50, 90), (62, 40)]
    return s + "".join(R(x, y, 10, 8, "#2b8a3e") + R(x+2, y-3, 2, 3, K) + R(x+6, y-3, 2, 3, K) for x, y in bugs)


def paint(a):
    pu = "#9c36b5"
    s = R(10, 50, 60, 70, "#adb5bd") + R(10, 50, 60, 8, "#868e96") + R(15, 70, 50, 30, P) + T(40, 90, "NEW", pu, 11)
    s += R(10, 40, 60, 12, pu) + R(20, 52, 8, 14, pu) + R(45, 52, 6, 10, pu)
    return s + R(80, 5, 10, 60, "#8a4a10") + R(75, 65, 20, 12, "#ced4da") + R(75, 77, 20, 18, pu) + R(82, 95, 6, 10, pu)


def gate(a):
    s = "".join(R(i*12, 0, 8, 125, "#74c0fc") for i in range(4)) + "".join(R(4+i*12, 0, 4, 125, "#d0ebff") for i in range(4))
    s += R(55, 10, 55, 8, "#e80012") + R(60, 18, 45, 5, "#e80012") + R(64, 18, 7, 107, "#e80012") + R(94, 18, 7, 107, "#e80012")
    return s + R(70, 70, 24, 14, "#ff922b") + R(64, 74, 8, 6, "#ff922b") + R(88, 66, 6, 6, "#ffd43b") + R(86, 72, 3, 3, K) + "".join(R(72+i*6, 92+i*8, 4, 4, P) for i in range(3))


def spoon(a):
    s = card(5, 15, 60, 90) + R(15, 25, 40, 40, "#dee2e6") + R(15, 70, 40, 4, "#ced4da") + R(15, 80, 30, 4, "#ced4da")
    s += "".join(R(2+i*7, 12+i*8, 9, 9, "#e80012") + R(56-i*7, 12+i*8, 9, 9, "#e80012") for i in range(11))
    return s + R(75, 10, 22, 16, "#ced4da") + R(80, 26, 10, 30, "#adb5bd") + R(88, 56, 10, 30, "#adb5bd") + R(80, 86, 10, 34, "#adb5bd")


def goldstar(a):
    y = "#ffd43b"; o = "#e8a400"
    s = card(15, 5, 80, 115, "#fff9db") + R(25, 15, 60, 50, "#c5f6fa")
    st = R(52, 72, 6, 6, y) + R(46, 78, 18, 6, y) + R(34, 84, 42, 8, y) + R(42, 92, 26, 6, y) + R(40, 98, 10, 8, o) + R(60, 98, 10, 8, o)
    return s + st + R(25, 15, 60, 4, o)


def shadowless(a):
    s = card(15, 0, 80, 110, "#fff3bf") + R(25, 12, 60, 46, "#a5d8ff") + "".join(R(87, 14+i*8, 3, 4, "#e80012") for i in range(6))
    return s + R(25, 66, 60, 4, "#ced4da") + R(25, 76, 50, 4, "#ced4da") + R(0, 114, 110, 14, K) + T(55, 125, "NO SHADOW", "#ffd43b")


def corner(a):
    s = card(10, 0, 75, 110, "#fff3bf") + R(20, 10, 55, 42, "#ffc9c9") + R(20, 60, 55, 4, "#ced4da") + R(20, 70, 45, 4, "#ced4da")
    s += "".join(R(62+dx, 88+dy, 3, 3, K) for dx, dy in [(0, 3), (3, 0), (8, 0), (11, 3), (11, 8), (8, 11), (3, 11), (0, 8)])
    return s + R(70, 70, 34, 34, K) + R(74, 74, 26, 26, "#d0ebff") + R(98, 100, 8, 8, K) + R(104, 106, 6, 18, "#8a4a10")


def tophat(a):
    s = R(25, 15, 60, 60, K) + R(25, 60, 60, 8, "#e80012") + R(10, 75, 90, 10, K)
    s += R(75, 30, 30, 6, K) + R(100, 30, 8, 6, P) + "".join(R(x, y, 6, 6, "#ffd43b") for x, y in [(100, 12), (90, 0), (106, 44)])
    return s + R(0, 100, 110, 14, K) + T(55, 111, "HOUDINI", "#ffd43b")


def helmet(a):
    g = "#343a40"; d = "#212529"; gd = "#d9b44a"
    s = R(52, 0, 6, 18, gd) + R(48, 14, 14, 6, gd) + R(35, 20, 40, 10, g) + R(25, 30, 60, 30, g) + R(25, 58, 60, 6, gd)
    s += R(15, 64, 25, 40, d) + R(70, 64, 25, 40, d) + "".join(R(18, 70+i*10, 19, 3, g) + R(73, 70+i*10, 19, 3, g) for i in range(3))
    return s + R(40, 64, 30, 20, "#212529")


def plane(a):
    y = "#ffd43b"
    s = R(0, 50, 100, 26, y) + R(95, 54, 15, 18, y) + R(0, 22, 18, 30, y) + R(35, 76, 40, 10, "#e8a400") + R(30, 40, 30, 10, "#e8a400")
    s += "".join(R(22+i*12, 56, 6, 6, "#1c7ed6") for i in range(6)) + R(102, 58, 6, 6, "#1c7ed6")
    return s + R(0, 100, 110, 14, K) + T(55, 111, "ANA 1998", "#ffd43b")


def question(a):
    b = "#4dabf7"
    s = R(30, 5, 50, 12, b) + R(20, 17, 15, 20, b) + R(75, 17, 15, 30, b) + R(55, 47, 25, 12, b) + R(48, 59, 15, 20, b) + R(48, 92, 15, 15, b)
    return s + "".join(R(x, y, 5, 5, P) for x, y in [(10, 60), (95, 75), (20, 100), (88, 8)])


def egg(a):
    s = R(5, 5, 100, 86, K) + R(12, 12, 86, 72, "#d0ebff")
    s += R(42, 22, 26, 8, P) + R(34, 30, 42, 10, P) + R(30, 40, 50, 30, P) + R(36, 70, 38, 8, P)
    s += R(38, 48, 8, 8, "#e80012") + R(60, 56, 8, 8, "#1c7ed6") + R(50, 36, 6, 6, "#e80012")
    return s + R(30, 91, 8, 12, K) + R(72, 91, 8, 12, K) + R(0, 108, 110, 14, K) + T(55, 119, "ON TV FIRST", "#ffd43b")


def washer(a):
    s = R(15, 5, 80, 110, "#dee2e6") + R(15, 5, 80, 18, "#adb5bd") + R(22, 10, 20, 8, K) + R(78, 10, 8, 8, "#e80012")
    s += R(30, 35, 50, 50, K) + R(36, 41, 38, 38, "#74c0fc") + R(48, 48, 10, 10, "#d0ebff")
    return s + R(54, 52, 10, 10, "#ffd43b") + R(48, 62, 10, 6, "#ffd43b") + R(42, 68, 10, 8, "#ffd43b") + R(15, 115, 80, 6, K)


def moneybag(a):
    s = R(42, 5, 26, 10, "#8a4a10") + R(48, 15, 14, 10, "#c98a4b") + R(30, 25, 50, 12, "#c98a4b") + R(20, 37, 70, 60, "#c98a4b") + R(28, 97, 54, 8, "#c98a4b")
    return s + T(55, 80, "$", "#2b8a3e", 40) + R(0, 110, 110, 14, K) + T(55, 121, "No.1 EVER", "#ffd43b")


def cal(a):
    s = R(10, 0, 90, 120, K) + R(15, 22, 80, 93, P) + R(15, 5, 80, 17, "#e80012") + R(30, 0, 6, 12, "#868e96") + R(74, 0, 6, 12, "#868e96")
    return s + T(55, 18, "FEB 1996", "#ffffff", 11) + T(55, 75, "27", K, 38) + T(55, 104, "RELEASE!", "#e80012", 11)


def abc(a):
    out = ""
    for i, ch in enumerate(["A", "B", "C", "D", "?", "!"]):
        x = (i % 3) * 37; y = (i // 3) * 58
        out += R(x, y, 34, 52, K) + R(x+3, y+3, 28, 46, P) + T(x+17, y+38, ch, K, 30)
    return out


def scale(a):
    s = R(52, 10, 6, 90, K) + R(5, 18, 100, 6, K) + R(30, 100, 50, 8, K)
    s += R(8, 24, 3, 22, K) + R(30, 24, 3, 22, K) + R(78, 24, 3, 22, K) + R(100, 24, 3, 22, K)
    s += R(2, 46, 36, 6, K) + R(72, 46, 36, 6, K) + R(8, 32, 24, 14, "#e599f7") + R(78, 32, 24, 14, "#f8a5d1")
    return s + R(0, 112, 110, 14, a) + T(55, 123, "4.0 = 4.0 KG", K)


def shop(label, roof="#e80012"):
    def f(a):
        s = R(5, 20, 100, 95, P) + R(0, 10, 110, 18, roof) + "".join(R(i*22, 28, 11, 8, "#ffffff") for i in range(5))
        s += R(15, 50, 35, 30, "#a5d8ff") + R(60, 50, 35, 65, "#8a4a10") + R(84, 80, 5, 5, "#ffd43b") + R(5, 115, 100, 6, K)
        return s + T(55, 24, label, "#ffffff", 11)
    return f


def jewel(a):
    gl = "#a5d8ff"
    s = R(30, 10, 50, 10, gl) + R(15, 20, 80, 10, gl) + R(5, 30, 100, 60, gl) + R(0, 90, 110, 10, "#2b8a3e")
    s += R(50, 15, 10, 75, "#1c7ed6") + R(53, 15, 4, 75, P) + "".join(R(10+i*20, 75, 12, 15, "#40c057") for i in range(5))
    return s + R(0, 108, 110, 14, K) + T(55, 119, "SINGAPORE", "#ffd43b")


def glitch(a):
    import random
    rnd = random.Random(151); cols = ["#1a1a1a", "#f5f5f0", "#868e96", "#ced4da"]
    s = "".join(R(rnd.randrange(0, 100), rnd.randrange(0, 80), rnd.choice([6, 10, 14]), rnd.choice([6, 10, 14]), rnd.choice(cols)) for _ in range(60))
    return s + R(0, 98, 110, 26, K) + T(55, 117, "ITEM x128", "#ffd43b", 14)


def handover(a):
    s = card(0, 10, 45, 65, "#d0ebff") + T(22, 48, "WotC", K, 9) + card(65, 10, 45, 65, "#fff3bf") + T(87, 48, "TPC", K, 9)
    s += R(45, 38, 14, 6, "#e80012") + R(55, 33, 6, 16, "#e80012")
    return s + R(0, 90, 110, 22, K) + T(55, 106, "2003", "#ffd43b", 14)


def printer(a):
    s = R(5, 40, 100, 50, "#adb5bd") + R(5, 40, 100, 10, "#868e96") + R(20, 5, 70, 38, P) + "".join(R(28+i*14, 12, 10, 14, "#ced4da") for i in range(4))
    return s + R(20, 75, 70, 6, K) + R(80, 60, 10, 6, "#40c057") + R(0, 100, 110, 22, K) + T(55, 116, "x1 ONLY", "#ffd43b", 14)


def deal(a):
    s = R(35, 15, 40, 10, "#5e3410") + R(5, 25, 100, 70, "#8a4a10") + R(5, 55, 100, 6, "#5e3410") + R(48, 50, 14, 16, "#d9b44a")
    return s + R(0, 104, 110, 18, K) + T(55, 118, "$325M", "#ffd43b", 14)


def sparkle(a):
    gd = "#ffd43b"
    s = R(25, 45, 50, 25, gd) + R(15, 50, 12, 15, gd) + R(5, 42, 12, 10, gd) + R(5, 63, 12, 10, gd) + R(62, 50, 5, 5, K) + R(40, 70, 14, 6, "#e8a400")
    st = lambda x, y: R(x+4, y, 4, 12, P) + R(x, y+4, 12, 4, P)
    return s + st(85, 10) + st(70, 85) + st(10, 15) + st(95, 60)


def lake(a):
    s = R(0, 40, 110, 80, "#1c7ed6") + "".join(R(8+i*26, 60+(i % 2)*20, 14, 4, "#74c0fc") for i in range(4))
    s += R(50, 22, 10, 20, "#e80012") + R(56, 14, 8, 12, "#e80012") + R(42, 30, 8, 12, "#e80012") + R(56, 30, 4, 4, P)
    return s + R(0, 0, 110, 14, K) + T(55, 11, "LAKE OF RAGE", "#ffd43b", 9)


def camera(a):
    s = R(5, 30, 100, 65, K) + R(15, 20, 25, 12, K) + R(80, 22, 18, 10, "#ffd43b") + R(35, 42, 44, 44, "#868e96") + R(42, 49, 30, 30, K) + R(50, 56, 10, 10, "#74c0fc")
    return s + card(55, 85, 50, 40, "#d3f9d8") + T(80, 112, "N64", K, 8)


def phone(a):
    s = R(25, 0, 60, 120, K) + R(30, 8, 50, 100, "#b2f2bb") + "".join(R(30, 20+i*25, 50, 4, "#ffffff") for i in range(4)) + R(52, 20, 4, 88, "#ffffff")
    return s + R(46, 40, 16, 16, "#e80012") + R(50, 56, 8, 8, "#e80012") + R(52, 44, 6, 6, "#ffffff")


def barcode(a):
    s = card(25, 0, 70, 105, "#fff3bf") + R(35, 10, 50, 40, "#d0ebff")
    s += "".join(R(31, 56+i*4, (i*7) % 9 + 3, 2, K) for i in range(10)) + "".join(R(33+i*5, 98, 3, (i*3) % 4 + 2, K) for i in range(11))
    return s + R(0, 60, 20, 50, "#5c5c66") + R(4, 66, 12, 8, "#74c0fc")


def fireworks(a):
    s = card(15, 0, 80, 115, "#e9ecef") + R(30, 15, 50, 40, P)
    dots = [(28, 62, "#e80012"), (45, 70, "#ffd43b"), (62, 64, "#1c7ed6"), (75, 80, "#40c057"), (35, 88, "#be4bdb"), (55, 95, "#ff922b"), (72, 100, "#e80012"), (25, 100, "#1c7ed6"), (82, 20, "#ffd43b"), (22, 20, "#40c057")]
    return s + "".join(R(x, y, 5, 5, c) + R(x-4, y+1, 3, 3, c) + R(x+6, y+1, 3, 3, c) for x, y, c in dots)


def stampx(a):
    s = R(25, 15, 60, 60, K) + R(30, 20, 50, 50, P) + T(55, 54, "1st", K, 18)
    s += "".join(R(15+i*8, 5+i*8, 10, 10, "#e80012") + R(85-i*8, 5+i*8, 10, 10, "#e80012") for i in range(10))
    return s + R(0, 100, 110, 22, K) + T(55, 116, "REPRINTS", "#ffd43b", 12)


def stamp1(a):
    s = R(5, 50, 100, 70, "#e80012") + R(5, 50, 100, 10, "#a51d1d") + T(55, 95, "STARTER", "#ffffff", 11)
    return s + R(35, 0, 40, 40, K) + R(39, 4, 32, 32, P) + T(55, 28, "1", K, 22)


def vending(a):
    s = R(15, 0, 80, 120, "#e80012") + R(22, 8, 66, 60, "#d0ebff") + "".join(R(28+(i % 3)*20, 14+(i//3)*26, 14, 20, ["#ffd43b", "#74c0fc", "#40c057"][i % 3]) for i in range(6))
    return s + R(22, 78, 40, 10, K) + R(70, 76, 14, 14, "#ffd43b") + R(30, 98, 50, 14, K) + T(55, 109, "1996", "#ffd43b", 10)


def flame(a):
    o = "#ff6b2b"; y = "#ffd43b"
    s = R(40, 0, 15, 20, o) + R(30, 20, 40, 20, o) + R(20, 40, 65, 40, o) + R(30, 80, 50, 15, o) + R(40, 40, 25, 30, y) + R(45, 70, 20, 15, y)
    return s + R(0, 100, 110, 22, K) + T(55, 117, "100 DMG", "#ffd43b", 14)


def pair(a):
    s = R(15, 30, 26, 26, "#c98a4b") + R(10, 56, 36, 50, "#8a4a10") + R(65, 62, 18, 18, "#c98a4b") + R(62, 80, 24, 30, "#1c7ed6")
    s += R(46, 76, 16, 6, "#c98a4b") + R(40, 0, 30, 18, "#e0b23a") + R(50, 18, 10, 8, "#b8891c") + R(44, 26, 22, 4, "#e0b23a")
    return s + R(0, 112, 110, 12, K)


def skyline(a):
    s = R(0, 30, 20, 70, "#adb5bd") + R(22, 10, 18, 90, "#868e96") + R(42, 40, 24, 60, "#adb5bd") + R(68, 0, 16, 100, "#868e96") + R(86, 35, 24, 65, "#adb5bd")
    s += "".join(R(26+(i % 2)*7, 18+(i//2)*12, 4, 6, "#ffd43b") for i in range(10))
    return s + R(0, 100, 110, 22, "#e80012") + T(55, 116, "NYC 2001", "#ffffff", 13)


def shield(a):
    o = R(11, 1, 88, 93, P) + R(21, 90, 68, 19, P) + R(36, 105, 38, 14, P)
    s = o + R(15, 5, 40, 85, "#0b0b0b") + R(55, 5, 40, 85, "#adb5bd") + R(25, 90, 30, 15, "#0b0b0b") + R(55, 90, 30, 15, "#adb5bd") + R(40, 105, 15, 10, "#0b0b0b") + R(55, 105, 15, 10, "#adb5bd")
    return s + R(28, 30, 12, 12, "#ffd43b") + R(68, 30, 14, 14, "#495057") + R(0, 118, 110, 12, K)


KINDS = {"tv": tv, "glove": glove, "snake": flip("SNAKE", "EKANS"), "motor": flip("MOTOR", "ROTOM"), "jar": jar, "paint": paint, "gate": gate, "spoon": spoon,
         "goldstar": goldstar, "shadowless": shadowless, "corner": corner, "tophat": tophat, "helmet": helmet, "plane": plane, "question": question,
         "egg": egg, "washer": washer, "moneybag": moneybag, "cal": cal, "abc": abc, "scale": scale, "shoptokyo": shop("TOKYO 1998"), "jewel": jewel,
         "glitch": glitch, "handover": handover, "printer": printer, "deal": deal, "sparkle": sparkle, "lake": lake, "camera": camera, "phone": phone,
         "barcode": barcode, "fireworks": fireworks, "stampx": stampx, "stamp1": stamp1, "vending": vending, "flame": flame, "pair": pair, "skyline": skyline, "shield": shield}
