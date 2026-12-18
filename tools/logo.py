"""Rebuild Pocket Companion's square project portrait from the game sprites."""
from art import ROOT, Pixel, fox, mix, scarf, star


def twilight():
    p = Pixel(128, 128)
    stops = [(0, "190f46"), (28, "472391"), (50, "8d3ec5"),
             (70, "f378a5"), (82, "ffc38d"), (127, "261854")]
    for (top, a), (bottom, b) in zip(stops, stops[1:]):
        for y in range(top, bottom + 1):
            p.rect(0, y, 128, 1, mix(a, b, (y-top)/(bottom-top)))
    p.glow(61, 34, 56, "c37cff", .85)
    for x, y, w in [(4, 62, 14), (17, 59, 9), (114, 55, 13),
                    (126, 59, 10), (6, 68, 20), (117, 65, 17)]:
        p.oval(x, y, w, 1, "fd9db4")
        p.oval(x+2, y-2, w//2, 1, "ffacc5")
    for x, y in [(7, 9), (31, 5), (48, 12), (92, 7), (120, 19), (124, 8),
                 (5, 32), (120, 39), (88, 13)]:
        p.rect(x, y, 2, 2, "daacff")
    for x, y, r in [(7, 21, 3), (42, 8, 2), (62, 10, 6), (77, 15, 3),
                    (120, 30, 5), (11, 50, 5), (109, 5, 2), (124, 47, 2)]:
        p.glow(x, y, 3*r, "ffbb57", .7)
        star(p, x, y, r, "ffd674")
        if r > 3:
            star(p, x, y, r-2, "fff9d2")

    # Silhouettes of distant peaks and firs frame the scarf.
    for x, y in [(5, 72), (24, 68), (110, 70), (126, 78)]:
        p.poly("6e3b94", x-26, 99, x, y, x+26, 99)
        p.poly("b45eaa", x-26, 99, x, y, x-3, y+9, x+1, y+7, x-2, 99)
        p.poly("ffb3bb", x-7, y+7, x, y, x+7, y+7, x+2, y+5,
               x+2, y+8, x-1, y+4, x-4, y+8, x-4, y+6)
    p.rect(0, 96, 128, 32, "342062")
    for x, y, shade in [(14, 87, "4c2f7b"), (23, 81, "4c2f7b"),
                        (5, 85, "2a1855"), (15, 97, "2a1855"), (124, 91, "2a1855")]:
        for i in range(5):
            w = 4+i*2
            top = y+i*8
            p.poly(shade, x-w, top+13, x, top, x+w, top+13, x, top+11)
    return p


def portrait():
    icon = Pixel(512, 512)
    icon.paste(twilight(), 0, 0, 4)
    pip = fox(1, 3)
    pip.paste(scarf(1, 1), 0, 0)
    # The thin rim light keeps the ear tips distinct against the night sky.
    outline = Pixel(64, 64)
    for y, row in enumerate(pip.data):
        for x, color in enumerate(row):
            if color[3]:
                outline.dot(x, y, "dbbaff")
    for dx, dy in [(0, -5), (5, 0), (-5, 0), (0, 5)]:
        icon.paste(outline, -24+dx, -14+dy, 10)
    icon.paste(pip, -24, -14, 10)
    return icon


if __name__ == "__main__":
    assets = ROOT / "docs" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    portrait().save(str(assets / "PocketCompanion-Logo"), asset=False)
