"""Two original backdrops for the 192 x 108 companion stage."""
import math
import random

from art import Pixel, mix, star


def sky(*stops):
    p = Pixel(256, 128)
    for (top, color), (bottom, end) in zip(stops, stops[1:]):
        for y in range(top, bottom + 1):
            p.rect(0, y, p.w, 1, mix(color, end, (y - top) / (bottom - top)))
    return p


def northern_lights(p, rng):
    # A second veil shows through the gaps in the nearer, folded curtain.
    for layer in (0, 1):
        for x in range(p.w):
            if layer:
                base = 19 + 10 * math.sin(x / 23 + 3) + 5 * math.sin(x / 14)
                edge = mix("5bf9c7", "99ffe3", .5 + .5 * math.cos(x / 12))
                wash = "04cba8"
            else:
                base = 22 + 8 * math.sin(x / 26) + 6 * math.cos(x / 13)
                edge = mix("55d9ff", "9d83ef", .5 + .5 * math.sin(x / 11))
                wash = "6367d4"
            base = round(base)
            height = int(21 + 6 * math.sin(x / 8) + rng.randrange(10))
            alpha = (.65 + .25 * math.sin(x / 10 + layer) + .1 * rng.random())
            for dy in range(-4, height):
                y = base - dy
                if y < 0:
                    break
                fade = (1 - abs(dy) / (height if dy >= 0 else 5)) ** 1.7
                color = mix(edge, wash, min(1, abs(dy) / 7))
                p.dot(x, y, mix(p.data[y][x], color, fade * alpha))


def pine(p, x, foot, h, near=False):
    if near:
        deep, mid, snow, cap = "101b41", "1d3e65", "376a8d", "86cdda"
    else:
        deep, mid, snow, cap = "1a325d", "235679", "397b96", "8ad3e2"
    p.rect(x - h // 50, foot - h, 1 + h // 25, h, deep)
    for i in range(5):
        top = foot - h + round(i * h * .154)
        base = top + round(h * (.26 + .016 * i))
        w = max(2, round(h * (.068 + .031 * i)))
        for sign in (-1, 1):
            a = x + sign * w
            b = x + sign * round(.67 * w)
            c = x + sign * round(.38 * w)
            p.poly(deep, x, top, b, base-4, a, base, b, base-1, b, base+1,
                   c, base-1, c, base+1, x, base)
            p.poly(mid, x, top, a, base-1, b, base-2, b, base-1, x, base-4)
            p.poly(snow, x, top, a, base-2, b, base-3, b, base-2,
                   c, base-4, c, base-3, x, base-5)
            if (x < 96) == (sign == 1):
                p.line((x, top), (a, base-2), cap)
                p.line((a, base-2), (b, base-3), cap)
        p.dot(x, top, cap)


def cabin(p):
    # Log walls in two planes, an attic window and a low drift on the eaves.
    for x, y, r in [(33, 47, 1), (32, 44, 2), (29, 41, 2), (30, 38, 2),
                    (34, 36, 2), (38, 35, 1), (40, 33, 1)]:
        p.glow(x, y, r * 2 + 1, "c5cee9", .8)
    p.rect(28, 60, 33, 17, "302043")
    p.rect(29, 62, 13, 14, "663752")
    p.poly("9c4d42", 43, 75, 43, 60, 52, 51, 59, 60, 59, 75)
    for y in range(64, 76, 3):
        p.rect(29, y, 13, 1, "422646")
        p.rect(43, y, 17, 1, "61304b")
    p.rect(42, 62, 2, 14, "3b2139")
    p.poly("192046", 23, 63, 34, 48, 53, 48, 65, 63, 61, 63,
           52, 53, 44, 64, 23, 64)
    p.poly("4493b3", 24, 61, 34, 48, 53, 48, 42, 61)
    p.poly("a6eeeb", 24, 60, 34, 48, 53, 48, 50, 51, 41, 51,
           38, 54, 38, 52, 33, 55, 35, 52)
    p.rect(24, 60, 19, 2, "c9f4ef")
    p.rect(28, 62, 2, 1, "9ddce6")
    p.rect(39, 62, 1, 2, "9ddce6")
    p.line((42, 60), (52, 48), "e3fff6", 2)
    p.line((52, 48), (64, 60), "96cddd", 2)
    p.rect(31, 47, 5, 9, "442542")
    p.rect(32, 47, 2, 8, "894357")
    p.rect(30, 46, 7, 2, "2b2241")
    p.rect(30, 45, 7, 1, "c1f7ef")
    p.rect(46, 66, 6, 10, "3b2037")
    p.rect(47, 67, 4, 9, "d16833")
    p.dot(50, 72, "ffeb85")
    for x, y, w, h in [(32, 66, 6, 5), (51, 57, 3, 4), (54, 65, 4, 6)]:
        p.rect(x-1, y-1, w+2, h+2, "51203a")
        p.glow(x + w//2, y + h//2, 12, "ff8127", .94)
        p.rect(x, y, w, h, "ffac3f")
        p.rect(x, y, w, h-1, "fff797")
        p.rect(x + w//2, y, 1, h, "bf6338")
        p.rect(x, y + h//2, w, 1, "bf6338")
    p.rect(45, 75, 8, 1, "f9b762")


def lantern(p, x, y):
    p.rect(x-1, y-23, 3, 24, "1c1a39")
    p.rect(x-1, y-21, 1, 20, "985452")
    p.line((x-5, y-20), (x, y-15), "392040")
    p.rect(x-10, y-21, 14, 2, "3c2740")
    p.rect(x-10, y-22, 14, 1, "b5e5f0")
    p.rect(x-1, y-24, 3, 1, "d9ffff")
    p.rect(x-8, y-19, 1, 3, "331f38")
    p.rect(x-11, y-16, 7, 1, "341d35")
    p.rect(x-10, y-15, 5, 6, "782a2d")
    p.rect(x-11, y-9, 7, 1, "321f40")
    p.glow(x-8, y-13, 17, "ff802d", .89)
    p.glow(x-8, y-13, 9, "ffb02f", .86)
    p.rect(x-9, y-15, 3, 5, "fff2a5")
    p.rect(x-8, y-14, 1, 3, "fffdf5")
    p.glow(x-8, y, 12, "ffb664", .78)


def aurora():
    rng = random.Random(430)
    p = sky((0, "121241"), (17, "19376a"), (36, "2d8296"), (54, "8be1d2"),
            (73, "326489"), (90, "284376"), (127, "212b57"))
    northern_lights(p, rng)
    for _ in range(127):
        p.dot(rng.randrange(192), rng.randrange(44),
              rng.choice(["8cbadf", "94e3ed", "ccfbff", "fff1bf"]))
    for x, y in [(18, 18), (56, 9), (74, 30), (103, 18), (130, 8), (165, 24), (184, 4)]:
        star(p, x, y, 2, "b4faff")
    p.glow(145, 20, 22, "a4f9f9", .8)
    for y in range(11, 30):
        for x in range(136, 155):
            if (x-145)**2 + (y-20)**2 <= 81 and (x-149)**2 + (y-17)**2 > 72:
                p.dot(x, y, "ffface" if y > 23 else "fffcef")
    for x, y, w in [(26, 34, 27), (46, 46, 22), (70, 37, 29), (97, 42, 25),
                    (124, 34, 30), (152, 45, 28), (177, 32, 29)]:
        p.poly("3b5685", x-w, 61, x, y, x+w, 61)
        p.poly("508eaa", x-w, 61, x, y, x-3, y+9, x+1, y+7, x-1, y+13, x+2, 61)
        p.poly("a2e6e9", x-w//3, y+(61-y)//3, x, y, x+w//3, y+(61-y)//3,
               x+2, y+4, x+3, y+8, x-1, y+4, x-5, y+8, x-4, y+5)
    for edge, color in [(58, "2c537e"), (63, "213f6c")]:
        for x in range(200):
            y = round(edge+2*math.sin(x/8)+2*math.cos(x/19)) - rng.randrange(5)
            p.rect(x, y, 1, 69-y, color)
    for y in range(67, 85):
        p.rect(0, y, 198, 1, mix("4ea9b6", "264477", (y-67)/17))
        for _ in range(14):
            p.rect(rng.randrange(192), y, rng.randrange(2, 9), 1,
                   rng.choice(["38789c", "536fa0", "63b6bc"]))
        p.rect(142 + rng.randrange(-7, 6), y, rng.randrange(2, 8), 1, "a1eedc")
    for x in range(0, 200, 5):
        if x < 77 or x > 147:
            pine(p, x, 73, rng.randrange(15, 34))
    for x in range(82):
        y = round(74 - 3*math.cos(x/19) + 4*math.sin(x/11))
        p.rect(x, y, 1, 87-y, "4888aa")
    cabin(p)
    for x, h in [(13, 55), (23, 34), (68, 22), (161, 37), (172, 51), (182, 44)]:
        pine(p, x, 79, h)
    for x, h in [(1, 83), (14, 45), (181, 59), (194, 90)]:
        pine(p, x, 88, h, True)

    # A moonlit shelf of snow with a switchback leading to the cottage.
    for x in range(200):
        y = round(83 - 7*math.exp(-((x-46)/31)**2) + 1.2*math.cos(x/9))
        p.rect(x, y, 1, 110-y, "356496")
        p.rect(x, y, 1, 4, "5798bf")
        p.rect(x, y, 1, 1, "95d9dd")
    p.poly("8cc4da", 47, 76, 52, 76, 42, 80, 68, 82, 72, 85, 52, 90,
           29, 91, 62, 84, 35, 81)
    p.glow(47, 76, 14, "ffb054", .85)
    for x in range(200):
        top = round(87 + 2*math.cos((x-85)/19) + 2*math.sin(x/33))
        for y in range(top, 110):
            falloff = min(1, abs(95-x)/114 + abs(91-y)/34)
            p.dot(x, y, mix("81c3dd", "273f71", falloff))
        p.rect(x, top, 1, 1, "a6e3ea")
    for _ in range(130):
        x, y = rng.randrange(192), rng.randrange(90, 109)
        p.rect(x, y, rng.randrange(1, 6), 1, mix(p.data[y][x], "d8f4ff", rng.random()*.43))
    for x in [134, 146, 158, 170, 182, 194]:
        p.rect(x, 83, 13, 2, "252342")
        p.rect(x, 82, 13, 1, "a0c9e2")
        p.rect(x-1, 80, 3, 9, "252342")
        p.rect(x-2, 79, 5, 2, "b8edff")
    lantern(p, 165, 91)
    for x, y, r in [(21, 103, 24), (7, 96, 15), (185, 100, 28), (166, 106, 21),
                    (49, 109, 25), (2, 109, 33), (190, 109, 26)]:
        p.oval(x, y, r, 6, "152554")
        p.oval(x, y-2, r, 5, "326096")
        p.oval(x, y-3, r-2, 4, "5096bb")
        p.oval(x, y-5, r-5, 2, "89d0e3")
    for x, y in [(16, 95), (30, 104), (175, 99), (183, 96), (4, 99), (157, 105)]:
        p.line((x-4, y-5), (x, y), "12264b")
        p.line((x, y), (x+4, y-8), "16244c")
        for dx, dy in [(-4, -6), (2, -7), (5, -9)]:
            p.oval(x+dx, y+dy, 2, 1, "173858")
            p.rect(x+dx, y+dy-1, 2, 2, "ed5265")
            p.dot(x+dx, y+dy-1, "ffa28d")
    for _ in range(72):
        x, y = rng.randrange(192), rng.randrange(35, 105)
        p.dot(x, y, "d4f4ff")
    for x, y in [(20, 62), (68, 45), (136, 56), (48, 92), (142, 99), (179, 75)]:
        star(p, x, y, 2, "bcf8ff")
    p.oval(96, 93, 34, 4, "395888")
    p.oval(96, 93, 25, 3, "253f70")
    return p


def cloud(p, x, y, r, light, puff, shade):
    # A shared, terraced underside makes the highlights read as a single mass.
    lobes = [(-1.9, .35), (-1.25, .58), (-.65, .55), (0, 1),
             (.72, .68), (1.25, .5), (1.73, .29)]
    for dy, color in [(0, light), (2, puff), (5, shade)]:
        for dx, scale in lobes:
            h = max(1, round(r * scale))
            for j in range(-h, 1):
                half = round(math.sqrt(h*h-j*j)*1.15)
                if j+dy <= 0:
                    p.rect(x+round(r*dx)-half, y+j+dy, 2*half+1, 1, color)
    p.rect(x-2*r, y+2, 2*r, 1, puff)
    p.rect(x+r, y+1, r+6, 1, shade)


def isle(p, x, y, w, distant=False):
    dark, rock, rim, soil, grass = (
        ("854876", "bb6175", "ee8a6c", "b35356", "ffbc52") if distant else
        ("442955", "744264", "ae5061", "a34842", "ffb333")
    )
    # Broken facets, suspended rock chips, vines and a sunlit grass cap.
    def shape(color, *points):
        p.poly(color, *((x+round(dx*w), y+round(dy*w)) for dx, dy in points))
    shape(dark, (-1, 0), (-.9, .24), (-.72, .28), (-.56, .54), (-.39, .46),
          (-.23, .72), (0, .88), (.14, .67), (.35, .59), (.43, .39),
          (.68, .47), (.75, .26), (.9, .25), (1, 0))
    shape(rock, (-1, 0), (-.9, .24), (-.72, .28), (-.56, .54), (-.46, .21),
          (-.26, .33), (-.2, .56), (0, .88), (-.03, .4), (.21, .12),
          (.31, .49), (.45, .16), (.65, .36), (.78, 0))
    shape(rim, (-.95, .06), (-.73, .26), (-.65, .16), (-.56, .4),
          (-.46, .09), (-.33, .23), (-.25, .1), (-.18, .44), (.04, .15), (.45, 0))
    shape(soil, (-1, 0), (-.8, .16), (-.5, .09), (-.3, .2),
          (.11, .09), (.48, .17), (.58, .08), (.84, .12), (1, 0))
    p.oval(x, y, w, 2, soil)
    p.oval(x, y-1, w, 2, grass)
    p.rect(x-w, y-2, w+3, 1, "fff18d")
    for dx, dy in [(-.91,.31), (-.7,.48), (-.35,.72), (.26,.63), (.84,.38)]:
        a, b = x+round(w*dx), y+round(w*dy)
        p.poly(rock, a-1,b, a+1,b, a,b+2)
    if not distant:
        for dx, length in [(-26, 7), (-24, 11), (11, 10), (21, 9), (23, 5)]:
            a = x + dx
            p.rect(a, y, 1, length, "38354b")
            for j in range(2, length, 3):
                p.rect(a-1, y+j, 2, 1, "8c7944")
        for j in range(26):
            a = x-16 + (1 if j > 8 else 0)
            for k, c in enumerate(["b6ffff", "5ddfdd", "36a6cd", "4580b5", "ffd497"]):
                p.dot(a+k, y+j, mix(c, p.data[y+j][a+k], (j/26)**2))
        p.rect(x-17, y-1, 6, 1, "fff6ce")
        p.rect(x-14, y+7, 1, 5, "a3ffff")


def tree(p, x, y, size):
    p.rect(x-1, y-size*2, 2, size*2, "602640")
    p.line((x, y-2), (x-3, y-size), "652743")
    p.line((x, y-2), (x+3, y-size-1), "652743")
    for dx, dy, r in [(-.6, 1.4, .7), (.45, 1.5, .85), (-.13, 2.2, .8)]:
        a, b, w = x+round(size*dx), y-round(size*dy), round(r*size)
        p.oval(a, b, w, w, "9a3541")
        p.oval(a-1, b-1, w, w-1, "e7522f")
        p.oval(a-1, b-2, w-1, w-2, "ff9226")
        p.rect(a-w, b-w, w, 1, "ffe365")


def windmill(p, x, y):
    # A tiled roof, a stone bell-shaped tower and four canvas sails.
    p.poly("5d2c4d", x-9,y, x-5,y-21, x+5,y-21, x+9,y)
    p.poly("e68050", x-8,y-1, x-4,y-20, x+3,y-20, x+5,y-1)
    p.poly("ffcb79", x-8,y-1, x-4,y-20, x,y-20, x-1,y-1)
    p.rect(x-4, y-6, 5, 7, "502344")
    p.oval(x-2, y-6, 2, 2, "502344")
    p.rect(x-3, y-6, 2, 3, "ffa438")
    p.rect(x+3, y-10, 2, 3, "793142")
    p.rect(x-9, y-11, 18, 2, "722941")
    p.poly("342349", x-8,y-19, x,y-29, x+8,y-19)
    p.poly("337786", x-7,y-20, x,y-29, x+2,y-20)
    p.line((x-8,y-20), (x,y-29), "fff7a5")
    p.rect(x, y-33, 1, 6, "5c2641")
    p.poly("e13b37", x+1,y-33, x+8,y-32, x+1,y-30)
    cy = y-18
    for i in range(4):
        angle = math.pi * (.164 + i / 2)
        c, s = math.cos(angle), math.sin(angle)
        def at(a, b):
            return x+round(a*c-b*s), cy+round(a*s+b*c)
        p.poly("672743", at(5, 0), at(19, 0), at(19, 5), at(5, 3))
        p.poly("fff2bd", at(6, 1), at(18, 1), at(18, 4), at(6, 2))
        for j in (10, 14):
            p.line(at(j, 1), at(j, 3), "eeb075")
        p.line(at(0, 0), at(19, 0), "56243d")
    p.oval(x, cy, 2, 2, "482440")
    p.oval(x, cy, 1, 1, "ffb348")


def sunset():
    rng = random.Random(821)
    p = sky((0, "713582"), (12, "cc5174"), (25, "fa7353"), (40, "ffad39"),
            (55, "ffe477"), (70, "f47b60"), (87, "a14c73"), (127, "31204b"))
    p.glow(52, 37, 63, "ffb923", .98)
    p.glow(52, 37, 32, "fff479", 1)
    for x, y, w in [(4, 13, 37), (37, 20, 24), (81, 14, 47), (119, 8, 22),
                    (153, 19, 25), (168, 6, 43), (100, 33, 21), (0, 29, 43)]:
        for _ in range(6):
            a, b = x+rng.randrange(w), y-rng.randrange(3)
            p.rect(a, b, rng.randrange(3, 13), 1, mix(p.data[b][a], "ffc06e", .43))
    p.oval(52, 37, 14, 14, "fff477")
    p.oval(52, 37, 13, 13, "fffbd2")
    p.rect(34, 42, 37, 1, "ffcf54")
    p.rect(31, 46, 33, 1, "ffbc46")
    for x, y, r in [(-3, 26, 12), (14, 32, 9), (36, 40, 5), (76, 48, 12),
                    (91, 43, 7), (115, 50, 12), (184, 31, 11), (191, 24, 10)]:
        cloud(p, x, y, r, "ffdf72", "ffac43", "f4784f")
    for x, y in [(26, 9), (74, 17), (86, 6), (126, 26), (176, 11), (59, 9)]:
        star(p, x, y, 2, "ffd697")
    for x, y in [(79, 25), (90, 21), (96, 26), (112, 19)]:
        p.line((x-3, y-1), (x, y+1), "903356")
        p.line((x, y+1), (x+3, y), "903356")
    for x, y, r in [(5, 49, 10), (52, 61, 11), (92, 61, 15), (130, 56, 10),
                    (185, 51, 12), (168, 64, 11)]:
        cloud(p, x, y, r, "fff69d", "ffcd63", "ff9960")
    isle(p, 106, 45, 9, True)
    isle(p, 22, 20, 7, True)
    isle(p, 30, 53, 21, True)
    tree(p, 36, 51, 4)
    tree(p, 24, 51, 7)
    isle(p, 155, 53, 31)
    tree(p, 175, 51, 5)
    tree(p, 135, 51, 4)
    windmill(p, 155, 51)
    for x, y, r in [(1, 72, 18), (21, 77, 12), (58, 74, 11), (82, 81, 15),
                    (116, 76, 10), (137, 80, 9), (179, 82, 14), (197, 69, 18)]:
        cloud(p, x, y, r, "ffbd75", "ef8169", "bb5977")
    for x, y, r in [(-2, 82, 14), (41, 91, 14), (65, 85, 10), (106, 93, 14),
                    (135, 88, 10), (179, 91, 13), (202, 84, 11)]:
        cloud(p, x, y, r, "fa9562", "b7506a", "773b68")
    # The near island's rim and a warmly lit path for the companion.
    for x in range(202):
        y = round(88+math.sin(x/11)-6*((x-96)/95)**2)
        p.rect(x, y, 1, 111-y, "49244a")
        p.rect(x, y, 1, 5, "be4b3c")
        p.rect(x, y, 1, 2, "f69133")
        p.rect(x, y-rng.randrange(3), 1, 2, "ffbe3d")
        for j in range(90, 110):
            t = max(0, 1 - abs(x-96)/83 - abs(j-92)/19)
            p.dot(x, j, mix("542644", "f68e41", t))
    for _ in range(180):
        x, y = rng.randrange(190), rng.randrange(91, 108)
        p.rect(x, y, rng.randrange(1, 5), 1, mix(p.data[y][x], "ffd161", rng.random()*.48))
    for start, end in [(0, 49), (146, 194)]:
        for y in (79, 84):
            p.rect(start, y, end-start, 2, "572341")
            p.rect(start, y, end-start, 1, "c35843")
        for x in range(start, end+1, 16):
            p.rect(x-2, 76, 4, 14, "411d3e")
            p.rect(x-2, 76, 4, 1, "ffb453")
            p.rect(x-2, 77, 1, 11, "ad4a3a")
    for _ in range(490):
        x, y = rng.randrange(192), rng.randrange(87, 114)
        if 54 < x < 138 and y < 104:
            continue
        color = rng.choice(["432042", "61233b", "a03737", "df4c28", "ef8725"])
        p.line((x, y), (x+rng.randrange(-3, 4), y-rng.randrange(1, 7)), color)
        if rng.random() < .16:
            p.rect(x, y-4, 2, 1, "ffb736")
    for x, y in [(7, 82), (18, 93), (34, 88), (161, 94), (176, 86), (188, 81)]:
        p.line((x+1, y+1), (x, y+14), "3a263c", 2)
        p.poly("43213b", x,y+11, x-6,y+5, x-2,y+6)
        p.poly("764236", x,y+10, x+6,y+4, x+5,y+8)
        for dx, dy in [(0,-3), (-2,-2), (-3,0), (-2,2), (0,3), (2,2), (3,0), (2,-2)]:
            p.oval(x+dx, y+dy, 1, 1, "ffed65" if dy < 0 else "ffab26")
        p.oval(x, y, 2, 2, "622437")
        p.rect(x-1, y-1, 2, 1, "ab5135")
    for x, y in [(12, 66), (28, 78), (52, 64), (55, 83), (41, 96), (144, 76),
                 (182, 61), (151, 88), (119, 70), (171, 99)]:
        p.glow(x, y, 5, "ffb51f", .65)
        p.dot(x, y, "fff7a6")
    p.oval(96, 93, 34, 4, "944136")
    p.oval(96, 93, 25, 3, "642441")
    return p


if __name__ == "__main__":
    aurora().save("Aurora", 2)
    sunset().save("Sunset", 2)
