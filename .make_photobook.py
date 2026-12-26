"""120 MINUTES — a FIFA World Cup 2026 photobook, A4 portrait."""
import glob, os, hashlib
from PIL import Image, ImageFilter, ImageOps
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

ROOT = "/Users/aish/Desktop/FIFA WC 26"
OUT = os.path.join(ROOT, "120 MINUTES - World Cup 2026 Photobook (A4).pdf")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
os.makedirs(CACHE, exist_ok=True)

SUP = "/System/Library/Fonts/Supplemental/"
for n, f in [("DIN", "DIN Condensed Bold.ttf"), ("Black", "Arial Black.ttf"),
             ("Serif", "Georgia.ttf"), ("SerifI", "Georgia Italic.ttf"),
             ("Sans", "Arial.ttf"), ("SansB", "Arial Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(n, SUP + f))

PW, PH = A4
MX = 14            # side margin (mm)
CW = 182           # content width (mm)
TOP = 22           # content top (mm from top edge)
PRINT_DPI = 200

NIGHT = (0.055, 0.067, 0.086)
INK = (0.08, 0.08, 0.1)
GREY = (0.45, 0.46, 0.5)
PAPER = (0.985, 0.98, 0.97)

def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

# ---------------------------------------------------------------- content
CHAPTERS = [
    ("1'", "CAMPEONES", "#C9A227", "We start at the end. One goal, ten men, and Spain on top of the world again."),
    ("13'", "REMEMBER ME", "#8B5CF6", "Last World Cups, final bows, and faces we will miss."),
    ("22'", "THE DUGOUT", "#0F9D8A", "The men in the technical area, and the ones who move the photographers."),
    ("29'", "THE SHOW", "#E0368C", "Three nations, sixteen cities, one opening night."),
    ("36'", "HOME COMFORTS", "#16A34A", "Mexico, the USA and Canada, in front of their own people."),
    ("42'", "FIRST TIMERS", "#F97316", "New flags, new anthems, and goals decades in the making."),
    ("47'", "THE TWELFTH MAN", "#E11D48", "It is the fans who make the World Cup what it is."),
    ("58'", "DRESS CODE OPTIONAL", "#EC4899", "Sharks, nuns, fries, and a chicken in a sombrero."),
    ("67'", "THROUGH THE LENS", "#2563EB", "The best seats in the house belonged to the photographers."),
    ("75'", "AT BOTH ENDS", "#65A30D", "Free kicks, penalties, and the keepers who stood in the way."),
    ("83'", "BLOOD, SWEAT AND TEARS", "#B91C1C", "Stitches, red cards and quiet moments in the tunnel."),
    ("89'", "INSTANT CLASSICS", "#0891B2", "Late goals, shootouts and upsets nobody saw coming."),
    ("101'", "THE STREETS WILL NEVER FORGET", "#D97706", "From Times Square to Chattogram, the party never stopped."),
    ("110'", "DESPAIR", "#64748B", "Every World Cup has one winner. This is everyone else."),
]

T = {  # photo number -> (headline, caption)
    1: ("THE LAST LOOK", "Not every story has a fairytale ending, but Messi's was one hell of a story."),
    2: ("HALF-TIME HEADLINER", "Not going to lie: the half-time show was lit."),
    3: ("10 v 11", "The moment it became ten against eleven."),
    4: ("THE ONLY GOAL", "The only goal of the final."),
    5: ("TORRES, AGAIN", "Spain in a final and Torres scores. You've heard that before."),
    6: ("THE LIFT", "Trophy ceremony, minus Trump."),
    7: ("CAMPEONES DEL MUNDO", "Champions of the world. Again."),
    8: ("RODRI · GOLDEN BALL", "The best player at the World Cup."),
    9: ("CUBARSÍ · BEST YOUNG PLAYER", "Got kicked into orbit in the final and still walked off with the award."),
    10: ("EIGHTEEN", "Just 18, and a Champions League away from completing football."),
    11: ("MADRID ERUPTS", "Madrid, the moment the whistle went."),
    12: ("THE MORNING AFTER", "Madrid, the morning after."),
    13: ("OCHOA", "Some things never change."),
    14: ("KDB", "Kevin De Bruyne, showing emotions. What!"),
    15: ("JUST A RANDOM GERMAN KEEPER", "Nothing to see here."),
    16: ("UNDRIBBLABLE", "Ha ha! Some people still believe I've never been dribbled past."),
    17: ("THE PRINCE", "The prince who never became king."),
    18: ("NO FILTER", "F*** you."),
    19: ("MODRIĆ", "Dobby is tired, master."),
    20: ("SIX FOR SIX", "The only man to score at six World Cups."),
    21: ("ONE LAST DANCE", "Six World Cups. One last dance."),
    22: ("MOVE THE PHOTOGRAPHER", "Tuchel couldn't see his players during the anthem, so he asked FIFA to move the photographers."),
    23: ("DON CARLO", "Carlo Ancelotti."),
    24: ("EL LOCO", "Marcelo Bielsa, front-row seat."),
    25: ("NAGELSMANN", "Julian Nagelsmann."),
    26: ("DESCHAMPS", "Underachiever."),
    27: ("ANOTHER LIONEL", "Another Argentine named Lionel."),
    28: ("THE ONLY ITALIAN", "The only Italian to feature at this World Cup."),
    29: ("THE AZTECA", "Hours before kick-off."),
    30: ("OPENING CEREMONY", "Let the show begin."),
    31: ("SHAKIRA", "Obviously."),
    32: ("AND WE'RE OFF", "The 2026 World Cup is under way."),
    33: ("MONTERREY", "Watching the opener."),
    34: ("SEATTLE", "From above."),
    35: ("WEATHER DELAY", "The Azteca, before Mexico v Ecuador."),
    36: ("QUIÑONES", "Opens Mexico's account in the opener."),
    37: ("JIMÉNEZ MAKES IT TWO", "Raúl Jiménez doubles the lead."),
    38: ("A GOAL IS A GOAL", "Pulisic celebrating a Paraguayan own goal."),
    39: ("LOS ANGELES TURNED UP", "Stars, stripes and sunglasses."),
    40: ("TILLMAN'S FREE KICK", "Against Belgium. Then Belgium scored four."),
    41: ("HISTORY, CANADA", "Canada's first ever World Cup knockout win."),
    42: ("150,000 v GERMANY", "A nation of about 150,000 scoring against Germany."),
    43: ("HOW THAT FELT", "In the stands."),
    44: ("UZBEKISTAN", "In the Azteca, standing for their anthem at a World Cup."),
    45: ("JORDAN SCORE", "Against Algeria."),
    46: ("52 YEARS", "Haiti fans when they scored against Morocco. Worth the 52-year wait."),
    47: ("IT IS WHAT IT IS", "A wall of noise."),
    48: ("VIKING BOAT ROW", "Row, row, row."),
    49: ("CLASSIC SPEED", "Wearing a Real Madrid jersey to a World Cup match."),
    50: ("BUENOS AIRES", "Not Jantar Mantar."),
    51: ("SOCCEROOS", "Australia, scarf up."),
    52: ("PEQUEÑO AFICIONADO", "A young Mexican fan."),
    53: ("CLEAN SHEET", "Japanese culture is unbelievable."),
    54: ("TORONTO", "Packed to the rafters."),
    55: ("DAKAR", "Watching Senegal play France."),
    56: ("ERBIL, IRAQ", "Watching from home."),
    57: ("GAZA", "Egypt v Argentina, screened in Gaza."),
    58: ("THE SHARK", "Cabo Verde's finest."),
    59: ("CHICKEN, SOMBRERO", "Brought a chicken. Gave it a sombrero."),
    60: ("MOROCCO, UP CLOSE", "Red, green, and an eye on the game."),
    61: ("HORSE POWER", "The Dutch brought horses. In orange cowboy hats."),
    62: ("CHAPULÍN × 2", "Two Chapulín Colorados."),
    63: ("FRITES", "Belgian fries, worn as a hat."),
    64: ("FRUIT BOWL", "Brazil, dressed as a fruit bowl."),
    65: ("PRAYING FOR MESSI", "Argentina fans, dressed as nuns."),
    66: ("LADY LIBERTY", "Showed up for the Round of 32."),
    67: ("EVERY EYE ON ONE MAN", "A corner of Kansas City."),
    68: ("A POOL OF LIGHT", "Mbappé."),
    69: ("FULL SPEED", "Elanga."),
    70: ("UPSIDE DOWN", "Álvarez against Switzerland. Getty flipped it 180°, and it works."),
    71: ("INFRARED", "Boston. Same pitch, different planet."),
    72: ("BOUNOU SAVES", "Mbappé's penalty."),
    73: ("AT FULL STRETCH", "Bellingham's diving header at the Azteca."),
    74: ("YOU CAN SEE THE SWEAT", "Haaland scores past Brazil."),
    75: ("YOU KNOW HOW THIS ENDS", "Messi. Free kick."),
    76: ("SHOUBIR SAVES", "A Messi penalty. Egypt still lose 3–2."),
    77: ("NUNO MENDES", "From a free kick against Uzbekistan."),
    78: ("SIMÓN DENIES RONALDO", "Not today."),
    79: ("BELLINGHAM", "In the quarter-final against Norway."),
    80: ("DIBU", "Doing everything he could in the final."),
    81: ("SAKA × 3", "A hat-trick in the Bronze Final."),
    82: ("GOLDEN GLOVE", "Unai Simón. One goal conceded all tournament."),
    83: ("THREE STITCHES", "Connor Metcalfe needed three."),
    84: ("RED AFTER VAR", "Balogun on Muharemović."),
    85: ("BIG DAN BURN SAID NO", "Jiménez went for the bicycle kick."),
    86: ("COOLING OFF", "Bruno Guimarães against Morocco."),
    87: ("ALONE", "Modrić with his thoughts before Panama."),
    88: ("THE TUNNEL", "Scotland, after the 3–0 loss to Brazil."),
    89: ("ARGENTINA v ENGLAND", "A semi-final the fans will remember for a very long time."),
    90: ("41 YEARS OLD", "Round of 16, and Ronaldo is still going for the bicycle kick."),
    91: ("NOBODY'S BINGO CARD", "Cabo Verde put two past Dibu Martínez."),
    92: ("GILL SAVES", "Paraguay's Orlando Gill denies Woltemade, and Germany go out on penalties."),
    93: ("GÓMEZ", "As Paraguay knock out Germany."),
    94: ("96TH MINUTE", "Kalajdžić equalises. Austria 3–3 Algeria."),
    95: ("89TH MINUTE", "Tielemans finishes Belgium's comeback against Senegal."),
    96: ("LATE, LATE", "Kane and Bellingham after the late goals against Congo DR."),
    97: ("JAPAN LEAD BRAZIL", "Bedlam on the touchline."),
    98: ("FINALLY", "Haaland gets his World Cup moment, and Brazil go home."),
    99: ("MISSED. 0–2. WON 3–2.", "Missed a penalty, went 2–0 down, won 3–2."),
    100: ("SCORES ANYWAY", "Mbappé misses a penalty, then scores anyway."),
    101: ("VOZINHA", "An instant social media star, his follower count growing from 50K overnight."),
    102: ("McGINN!", "Scotland fans when McGinn scored against Haiti."),
    103: ("MERLIN THE DUCK", "Mexico's biggest fan."),
    104: ("EL ÁNGEL", "Colombia fans at the Angel of Independence, Mexico City."),
    105: ("TIMES SQUARE", "The red steps, Norway edition."),
    106: ("CHATTOGRAM", "Bangladesh. Climbing a monument to watch Argentina v England."),
    107: ("THE YAMALS", "Lamine Yamal, his little brother Keyne, and the World Cup."),
    108: ("PASSING OF THE TORCH", "Spain's future, Argentina's legend."),
    109: ("GUARD OF HONOUR", "Even the winners had time for Messi."),
    110: ("THE LAST DANCE ENDS", "Dallas."),
    111: ("NO CROWN", "And the Prince's story ends without one."),
    112: ("TAH", "His penalty in the shootout. Germany go out."),
    113: ("TAKING IT WELL", "Germany out in the Round of 32 on penalties."),
    114: ("THE HOSTS ARE OUT", "1–4 to Belgium in Seattle."),
    115: ("COLOMBIA", "Out on penalties to Switzerland."),
    116: ("HAKIMI", "After Morocco's quarter-final exit."),
    117: ("STILL WAITING", "Harry Kane."),
    118: ("MBAPPÉ WALKS OFF", "After the Bronze Final."),
    119: ("SILVER", "So close, again."),
    120: ("NOT MEANT TO BE", "Sometimes it's just not meant to be."),
}

# focus point (x, y) for cropping, 0..1; default (0.5, 0.4)
FOCUS = {2: (0.6, 0.45), 27: (0.5, 0.85), 50: (0.5, 0.6), 71: (0.5, 0.55), 61: (0.5, 0.35),
         5: (0.5, 0.35), 105: (0.5, 0.5), 106: (0.5, 0.5), 29: (0.5, 0.5), 34: (0.5, 0.6),
         30: (0.5, 0.55), 109: (0.5, 0.5), 44: (0.5, 0.6), 47: (0.5, 0.5)}

# pages per chapter: (layout, [photo numbers], optional quote)
PLAN = [
    [("feature", [1]), ("portrait", [4, 3, 5, 2]), ("poster", [7]),
     ("hero", [6, 8, 9]), ("portrait", [10, 11, 12], "MADRID DIDN'T SLEEP.")],
    [("grid", [13, 14, 15, 16], "SOME FACES ONLY COME AROUND EVERY FOUR YEARS."),
     ("portrait", [18, 17, 19], "ONE MORE FOR THE ROAD."), ("feature", [20]), ("poster", [21])],
    [("hero", [22, 23, 24]), ("portrait", [28, 25, 26, 27])],
    [("strip", [29, 34, 30]), ("feature", [31]), ("stack", [32, 33]), ("poster", [35])],
    [("stack", [36, 37]), ("hero", [38, 39, 40]), ("feature", [41])],
    [("stack", [42, 43]), ("hero", [46, 44, 45])],
    [("hero", [48, 49, 51]), ("portrait", [56, 52, 53, 50]), ("stack", [55, 54]), ("stack", [47, 57])],
    [("duo", [60, 63, 61]), ("grid", [58, 59, 62, 64], "NOBODY SAID ANYTHING ABOUT A DRESS CODE."),
     ("stack", [65, 66])],
    [("poster", [68]), ("stack", [67, 69]), ("portrait", [70, 72, 73, 71]), ("feature", [74])],
    [("hero", [75, 76, 77]), ("portrait", [79, 78, 80], "SCORE ONE, SAVE ONE."), ("stack", [81, 82])],
    [("stack", [83, 85]), ("portrait", [88, 84, 86], "IT HURTS BECAUSE IT MATTERS."), ("poster", [87])],
    [("feature", [89]), ("hero", [90, 91, 94]), ("stack", [92, 93]),
     ("grid", [95, 96, 97, 99], "NEVER LEAVE EARLY."), ("stack", [98, 100])],
    [("feature", [101]), ("hero", [102, 103, 104]), ("stack", [105, 106]),
     ("portrait", [108, 107, 109], "ONE ERA ENDS. ANOTHER BEGINS.")],
    [("poster", [110]), ("hero", [111, 112, 113]), ("stack", [114, 115]),
     ("hero", [117, 116, 118]), ("poster", [119]), ("poster", [120])],
]

FILES = {}
for p in glob.glob(os.path.join(ROOT, "[0-9]*", "*.jpg")):
    FILES[int(os.path.basename(p)[:3])] = p
# use AI-upscaled copies when present (same name, any extension, in ROOT/_upscaled)
UPSCALED = os.path.join(ROOT, "_upscaled")
for p in glob.glob(os.path.join(UPSCALED, "*")):
    if os.path.basename(p)[:3].isdigit():
        FILES[int(os.path.basename(p)[:3])] = p
assert sorted(FILES) == list(range(1, 121))
used = [n for ch in PLAN for pg in ch for n in pg[1]]
assert sorted(used) == list(range(1, 121)), set(range(1, 121)) ^ set(used)

# ---------------------------------------------------------------- helpers
def Y(y_mm, h_mm=0):  # top-left mm -> reportlab bottom-left points
    return PH - (y_mm + h_mm) * mm

def prep(num, w_mm, h_mm, dpi=PRINT_DPI, focus=None, gray=False):
    """Crop to frame aspect around focus, resample to print size, light sharpen."""
    fx, fy = focus or FOCUS.get(num, (0.5, 0.4))
    key = hashlib.md5(f"{num}{w_mm:.2f}{h_mm:.2f}{dpi}{fx}{fy}{gray}".encode()).hexdigest()[:12]
    out = os.path.join(CACHE, f"{num:03d}_{key}.jpg")
    if os.path.exists(out):
        return out
    im = ImageOps.exif_transpose(Image.open(FILES[num])).convert("RGB")
    iw, ih = im.size
    target = w_mm / h_mm
    if iw / ih > target:      # too wide: crop sides
        cw = ih * target; x0 = min(max(fx * iw - cw / 2, 0), iw - cw)
        im = im.crop((round(x0), 0, round(x0 + cw), ih))
    else:                      # too tall: crop top/bottom
        ch = iw / target; y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
        im = im.crop((0, round(y0), iw, round(y0 + ch)))
    px = (round(w_mm / 25.4 * dpi), round(h_mm / 25.4 * dpi))
    up = px[0] > im.size[0]
    im = im.resize(px, Image.LANCZOS)
    if up:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2))
    if gray:
        im = ImageOps.grayscale(im).convert("RGB")
    im.save(out, quality=88, optimize=True)
    return out

def aspect(num):
    w, h = Image.open(FILES[num]).size
    return w / h

def img(c, num, x, y, w, h, **kw):
    c.drawImage(prep(num, w, h, **kw), x * mm, Y(y, h), w * mm, h * mm)

def wrap(text, font, size, width_mm):
    return simpleSplit(text, font, size, width_mm * mm)

def fit_size(text, font, size, width_mm, min_size=8):
    while pdfmetrics.stringWidth(text, font, size) > width_mm * mm and size > min_size:
        size -= 0.5
    return size

def spaced(c, x, y, text, font, size, spacing=1.5, color=None, right=False):
    """Letter-spaced small caps label (x, y in mm, top-left baseline)."""
    if color: c.setFillColorRGB(*color)
    t = c.beginText(); t.setFont(font, size); t.setCharSpace(spacing)
    w = pdfmetrics.stringWidth(text, font, size) + spacing * (len(text) - 1)
    t.setTextOrigin((x * mm - w) if right else x * mm, Y(y)); t.textOut(text); t.setCharSpace(0); c.drawText(t)

class Book:
    def __init__(self):
        self.c = canvas.Canvas(OUT, pagesize=A4)
        self.c.setTitle("120 Minutes — FIFA World Cup 2026 in Photographs")
        self.c.setAuthor("aish")
        self.page = 0
        self.order = {}        # photo num -> (display index, page)
        self.chapter = None
        self.acc = INK

    def new_page(self, dark=False, folio=True):
        if self.page:
            self.c.showPage()
        self.page += 1
        c = self.c
        c.setFillColorRGB(*(NIGHT if dark else PAPER))
        c.rect(0, 0, PW, PH, fill=1, stroke=0)
        if folio and self.chapter:
            col = (0.55, 0.57, 0.62) if dark else GREY
            even = self.page % 2 == 0
            minute, title = self.chapter[0], self.chapter[1]
            if even:
                spaced(c, MX, 12, "120 MINUTES", "SansB", 6.5, 1.6, col)
            else:
                spaced(c, MX + CW, 12, f"{minute}  {title}", "SansB", 6.5, 1.6, col, right=True)
            c.setFillColorRGB(*self.acc)
            c.setFont("DIN", 11)
            if even: c.drawString(MX * mm, Y(288), str(self.page))
            else: c.drawRightString((MX + CW) * mm, Y(288), str(self.page))

    def register(self, num):
        if num not in self.order:
            self.order[num] = (len(self.order) + 1, self.page)
        return self.order[num][0]

    def caption(self, num, x, y, w, dark=False, size=15, align="left"):
        c = self.c
        idx = self.register(num)
        head, line = T[num]
        tag = f"{idx:03d}"
        hs = fit_size(head, "DIN", size, w - 10)
        if align == "right":
            c.setFont("DIN", hs); c.setFillColorRGB(*((1, 1, 1) if dark else INK))
            c.drawRightString((x + w) * mm, Y(y + hs * 0.33), head)
            hw = pdfmetrics.stringWidth(head, "DIN", hs) / mm
            c.setFont("SansB", 6.5); c.setFillColorRGB(*self.acc)
            c.drawRightString((x + w - hw - 2) * mm, Y(y + hs * 0.33), tag)
        else:
            c.setFont("SansB", 6.5); c.setFillColorRGB(*self.acc)
            c.drawString(x * mm, Y(y + hs * 0.33), tag)
            c.setFont("DIN", hs); c.setFillColorRGB(*((1, 1, 1) if dark else INK))
            c.drawString((x + 8) * mm, Y(y + hs * 0.33), head)
        c.setFont("SerifI", 8.8)
        c.setFillColorRGB(*((0.72, 0.73, 0.77) if dark else (0.3, 0.3, 0.34)))
        lx = x if align == "right" else x + 8
        lw = w - (0 if align == "right" else 8)
        for i, ln in enumerate(wrap(line, "SerifI", 8.8, lw)[:3]):
            yy = Y(y + hs * 0.33 + 4.6 + i * 3.9)
            if align == "right": c.drawRightString((x + w) * mm, yy, ln)
            else: c.drawString(lx * mm, yy, ln)

    def quote(self, text, x, y, w, h, size=34):
        c = self.c
        c.setFillColorRGB(*self.acc); c.rect(x * mm, Y(y, 2.2), 14 * mm, 2.2 * mm, fill=1, stroke=0)
        lines = wrap(text, "DIN", size, w)
        while len(lines) * size * 0.95 / mm > h - 8 and size > 14:
            size -= 2; lines = wrap(text, "DIN", size, w)
        c.setFont("DIN", size); c.setFillColorRGB(*INK)
        for i, ln in enumerate(lines):
            c.drawString(x * mm, Y(y + 6 + size * 0.36 + i * size * 0.34), ln)

    # ------------------------------------------------------------ layouts
    def L_hero(self, a, b, c_):
        self.new_page()
        img(self.c, a, MX, TOP, CW, 128)
        self.caption(a, MX, TOP + 128 + 6, CW, size=20)
        gw = (CW - 5) / 2
        for i, n in enumerate((b, c_)):
            x = MX + i * (gw + 5)
            img(self.c, n, x, 172, gw, 70)
            self.caption(n, x, 242 + 5.5, gw)

    def L_stack(self, a, b):
        self.new_page()
        img(self.c, a, MX, TOP, CW, 108)
        self.caption(a, MX, TOP + 108 + 5.5, CW, size=17)
        img(self.c, b, MX, 152, CW, 108)
        self.caption(b, MX, 260 + 5.5, CW, size=17, align="right")

    def L_strip(self, a, b, c_):
        self.new_page()
        for i, n in enumerate((a, b, c_)):
            y = TOP + i * 86
            img(self.c, n, MX, y, CW, 68)
            self.caption(n, MX, y + 68 + 5.5, CW, align="right" if i % 2 else "left")

    def L_grid(self, a, b, c_, d, q):
        self.new_page()
        self.quote(q, MX, TOP, CW, 50, size=40)
        gw = (CW - 5) / 2
        for i, n in enumerate((a, b, c_, d)):
            r, col = divmod(i, 2)
            x, y = MX + col * (gw + 5), 80 + r * 96
            img(self.c, n, x, y, gw, 72)
            self.caption(n, x, y + 72 + 5.5, gw)

    def L_portrait(self, p, a, b, c_=None, q=None):
        self.new_page()
        pw, ph = 104, 156
        img(self.c, p, MX, TOP, pw, ph)
        self.caption(p, MX, TOP + ph + 5.5, pw, size=17)
        rx, rw = MX + pw + 6, CW - pw - 6
        rh = rw / 1.5
        img(self.c, a, rx, TOP, rw, rh)
        self.caption(a, rx, TOP + rh + 5.5, rw, size=13)
        y2 = TOP + rh + 26
        img(self.c, b, rx, y2, rw, rh)
        self.caption(b, rx, y2 + rh + 5.5, rw, size=13)
        if c_:
            img(self.c, c_, MX, 202, CW, 60)
            self.caption(c_, MX, 262 + 5.5, CW, align="right")
        elif q:
            self.quote(q, MX, 212, CW, 62, size=48)

    def L_duo(self, p1, p2, a):
        self.new_page()
        gw = (CW - 5) / 2
        for i, n in enumerate((p1, p2)):
            x = MX + i * (gw + 5)
            img(self.c, n, x, TOP, gw, 128)
            self.caption(n, x, TOP + 128 + 5.5, gw)
        img(self.c, a, MX, 172, CW, 92)
        self.caption(a, MX, 264 + 5.5, CW, align="right")

    def L_feature(self, a):
        self.new_page()
        c = self.c
        idx = self.register(a)
        head, line = T[a]
        c.setFillColorRGB(*self.acc); c.setFont("DIN", 13)
        c.drawString(MX * mm, Y(TOP + 4), f"NO. {idx:03d}")
        size = 92
        lines = wrap(head, "DIN", size, CW)
        while len(lines) > 2 and size > 40:
            size -= 4; lines = wrap(head, "DIN", size, CW)
        c.setFont("DIN", size); c.setFillColorRGB(*INK)
        y = TOP + 10
        for ln in lines:
            y += size * 0.34
            c.drawString(MX * mm, Y(y), ln)
            y += 2
        c.setFont("SerifI", 15); c.setFillColorRGB(0.3, 0.3, 0.34)
        for i, ln in enumerate(wrap(line, "SerifI", 15, 140)):
            c.drawString(MX * mm, Y(y + 10 + i * 6.5), ln)
        ih = 150
        img(c, a, MX, 279 - ih, CW, ih)

    def L_poster(self, a):
        self.new_page(dark=True)
        c = self.c
        idx = self.register(a)
        head, line = T[a]
        ar = aspect(a)
        maxw, maxh = CW, 178
        w = min(maxw, maxh * ar); h = w / ar
        if ar < 1:      # portrait: pin to the left, text beside
            w, h = 126, 189
            top = (297 - h) / 2
            img(c, a, MX, top, w, h)
            tx, tw = MX + w + 8, CW - w - 8
            c.setFillColorRGB(*self.acc); c.setFont("DIN", 13)
            c.drawString(tx * mm, Y(top + 6), f"NO. {idx:03d}")
            size = 60
            lines = wrap(head, "DIN", size, tw)
            while any(pdfmetrics.stringWidth(l, "DIN", size) > tw * mm for l in lines) or len(lines) > 4:
                size -= 2; lines = wrap(head, "DIN", size, tw)
            c.setFont("DIN", size); c.setFillColorRGB(1, 1, 1)
            y = top + 12
            for ln in lines:
                y += size * 0.34; c.drawString(tx * mm, Y(y), ln); y += 1
            c.setFont("SerifI", 11); c.setFillColorRGB(0.72, 0.73, 0.77)
            for i, ln in enumerate(wrap(line, "SerifI", 11, tw)):
                c.drawString(tx * mm, Y(y + 9 + i * 5), ln)
        else:
            size = fit_size(head, "DIN", 96, CW)
            nlines = len(wrap(line, "SerifI", 13, CW))
            y = 272 - (nlines - 1) * 6 - 9          # headline baseline
            ytxt = y - size * 0.34 - 8              # top of the text block
            x = MX + (CW - w) / 2
            img(c, a, x, TOP + 6 + (ytxt - TOP - 6 - h) / 2, w, h)
            c.setFillColorRGB(*self.acc); c.setFont("DIN", 13)
            c.drawString(MX * mm, Y(ytxt + 2), f"NO. {idx:03d}")
            c.setFont("DIN", size); c.setFillColorRGB(1, 1, 1)
            c.drawString(MX * mm, Y(y), head)
            c.setFont("SerifI", 13); c.setFillColorRGB(0.72, 0.73, 0.77)
            for i, ln in enumerate(wrap(line, "SerifI", 13, CW)):
                c.drawString(MX * mm, Y(y + 9 + i * 6), ln)

    # ------------------------------------------------------------ section pages
    def match_clock(self, x, y, w, minute, dark=True):
        """Horizontal 0'–120' match timeline with the chapter minute marked."""
        c = self.c
        m = int(minute.rstrip("'"))
        base = (0.25, 0.27, 0.32) if dark else (0.85, 0.85, 0.85)
        c.setStrokeColorRGB(*base); c.setLineWidth(1.4)
        c.line(x * mm, Y(y), (x + w) * mm, Y(y))
        c.setStrokeColorRGB(*self.acc); c.setLineWidth(3)
        c.line(x * mm, Y(y), (x + w * m / 120) * mm, Y(y))
        c.setFont("DIN", 8)
        for t in (0, 15, 30, 45, 60, 75, 90, 105, 120):
            tx = x + w * t / 120
            c.setStrokeColorRGB(*base); c.setLineWidth(0.8)
            c.line(tx * mm, Y(y + 1.6), tx * mm, Y(y + 3.2))
            c.setFillColorRGB(*((0.5, 0.52, 0.58) if dark else GREY))
            lbl = {45: "HT", 90: "FT", 120: "AET"}.get(t, f"{t}'")
            c.drawCentredString(tx * mm, Y(y + 7), lbl)
        c.setFillColorRGB(*self.acc)
        c.circle((x + w * m / 120) * mm, Y(y), 2.2 * mm, fill=1, stroke=0)

    def opener(self, i, ch, nums):
        minute, title, colr, intro = ch
        self.chapter = ch; self.acc = hexc(colr)
        self.new_page(dark=True, folio=False)
        c = self.c
        c.setFillColorRGB(*self.acc); c.rect(0, Y(0, 6), PW, 6 * mm, fill=1, stroke=0)
        spaced(c, MX, 24, f"CHAPTER {i + 1:02d}", "SansB", 8, 3, self.acc)
        spaced(c, MX + CW, 24, f"{len(nums)} PHOTOGRAPHS", "SansB", 8, 3, (0.55, 0.57, 0.62), right=True)
        self.match_clock(MX, 36, CW, minute)
        # giant minute
        size = fit_size(minute, "DIN", 330, CW)
        c.setFont("DIN", size); c.setFillColorRGB(*self.acc)
        c.drawString((MX - 2) * mm, Y(48 + size * 0.36), minute)
        y = 48 + size * 0.36 + 18
        ts = 54
        lines = wrap(title, "Black", ts, CW)
        while len(lines) > 3: ts -= 4; lines = wrap(title, "Black", ts, CW)
        c.setFont("Black", ts); c.setFillColorRGB(1, 1, 1)
        for ln in lines:
            y += ts * 0.36; c.drawString(MX * mm, Y(y), ln); y += 2
        c.setFont("SerifI", 14); c.setFillColorRGB(0.72, 0.73, 0.77)
        for k, ln in enumerate(wrap(intro, "SerifI", 14, 150)):
            c.drawString(MX * mm, Y(y + 10 + k * 6.5), ln)
        # thumbnail strip of the chapter's photos, in grayscale
        n = len(nums); gap = 2
        tw = min(22, (CW - gap * (n - 1)) / n)
        for k, num in enumerate(nums):
            img(c, num, MX + k * (tw + gap), 279 - tw, tw, tw, dpi=300, gray=True)
        c.setFillColorRGB(*self.acc)
        c.rect(MX * mm, Y(279 - tw - 4, 1), (n * (tw + gap) - gap) * mm, 1 * mm, fill=1, stroke=0)

    def cover(self):
        self.new_page(folio=False)
        c = self.c
        cols, rows = 10, 12
        tw, th = PW / mm / cols, PH / mm / rows
        nums = list(range(1, 121))
        # a scrambled-but-stable order so neighbours aren't all from one chapter
        nums.sort(key=lambda n: hashlib.md5(str(n).encode()).hexdigest())
        for k, num in enumerate(nums):
            r, col = divmod(k, cols)
            img(c, num, col * tw, r * th, tw, th, dpi=250)
        # dark gradient up from the bottom
        for k in range(60):
            c.setFillColorRGB(*NIGHT); c.setFillAlpha(min(0.97, 0.25 + k * 0.02))
            c.rect(0, Y(297 - 175 + k * 2.9, 3), PW, 3 * mm, fill=1, stroke=0)
        c.setFillAlpha(1)
        c.setFillColorRGB(*NIGHT); c.rect(0, 0, PW, 120 * mm, fill=1, stroke=0)
        gold = hexc("#C9A227")
        c.setFillColorRGB(*gold); c.rect(0, Y(0, 7), PW, 7 * mm, fill=1, stroke=0)
        spaced(c, MX, 168, "FIFA WORLD CUP 2026  ·  CANADA  ·  MEXICO  ·  USA", "SansB", 8.5, 2.6, gold)
        c.setFont("DIN", 230); c.setFillColorRGB(1, 1, 1)
        c.drawString((MX - 3) * mm, Y(246), "120'")
        c.setFont("Black", 40); c.setFillColorRGB(1, 1, 1)
        c.drawString(MX * mm, Y(264), "MINUTES")
        c.setFont("SerifI", 13); c.setFillColorRGB(0.72, 0.73, 0.77)
        c.drawString(MX * mm, Y(276), "The World Cup in 120 photographs")
        # scoreboard
        bx, by, bw, bh = 128, 252, 68, 24
        c.setFillColorRGB(0.12, 0.13, 0.16); c.roundRect(bx * mm, Y(by, bh), bw * mm, bh * mm, 2 * mm, fill=1, stroke=0)
        spaced(c, bx + bw / 2 - 12, by + 6, "FINAL · FT", "SansB", 6.5, 2, gold)
        c.setFont("DIN", 26); c.setFillColorRGB(1, 1, 1)
        c.drawString((bx + 5) * mm, Y(by + 18), "ESP")
        c.drawRightString((bx + bw - 5) * mm, Y(by + 18), "ARG")
        c.setFillColorRGB(*gold); c.drawCentredString((bx + bw / 2) * mm, Y(by + 18), "1–0")

    def title_page(self):
        self.new_page(folio=False)
        c = self.c
        c.setFont("DIN", 120); c.setFillColorRGB(*INK)
        c.drawString(MX * mm, Y(120), "120'")
        c.setFont("Black", 30); c.drawString(MX * mm, Y(136), "MINUTES")
        c.setFillColorRGB(*hexc("#C9A227")); c.rect(MX * mm, Y(146, 2.2), 14 * mm, 2.2 * mm, fill=1, stroke=0)
        c.setFont("SerifI", 14); c.setFillColorRGB(0.3, 0.3, 0.34)
        for i, ln in enumerate(["The FIFA World Cup 2026 in 120 photographs,",
                                "fourteen chapters, and one very long match."]):
            c.drawString(MX * mm, Y(160 + i * 7), ln)
        spaced(c, MX, 272, "11 JUNE – 19 JULY 2026  ·  48 TEAMS  ·  16 CITIES  ·  104 MATCHES", "SansB", 7, 2, GREY)

    def contents(self, starts):
        self.new_page(folio=False)
        c = self.c
        c.setFont("DIN", 60); c.setFillColorRGB(*INK)
        c.drawString(MX * mm, Y(42), "TEAM SHEET")
        spaced(c, MX, 52, "CONTENTS", "SansB", 8, 3, GREY)
        y0, step = 70, 15
        lx = MX + 30
        c.setStrokeColorRGB(0.85, 0.85, 0.85); c.setLineWidth(1)
        c.line(lx * mm, Y(y0 - 6), lx * mm, Y(y0 + step * 13 + 4))
        for i, ch in enumerate(CHAPTERS):
            minute, title, colr, intro = ch
            y = y0 + i * step
            col = hexc(colr)
            c.setFillColorRGB(*col); c.circle(lx * mm, Y(y - 2.5), 1.6 * mm, fill=1, stroke=0)
            c.setFont("DIN", 26); c.drawRightString((lx - 6) * mm, Y(y), minute)
            c.setFont("Black", 12); c.setFillColorRGB(*INK)
            c.drawString((lx + 7) * mm, Y(y - 2), title)
            c.setFont("SerifI", 8.5); c.setFillColorRGB(0.4, 0.4, 0.44)
            c.drawString((lx + 7) * mm, Y(y + 3), intro)
            c.setFont("DIN", 16); c.setFillColorRGB(*INK)
            c.drawRightString((MX + CW) * mm, Y(y), str(starts[i]))
        y = y0 + 14 * step
        c.setFillColorRGB(*INK); c.circle(lx * mm, Y(y - 2.5), 1.6 * mm, fill=1, stroke=0)
        c.setFont("DIN", 26); c.drawRightString((lx - 6) * mm, Y(y), "FT")
        c.setFont("Black", 12); c.drawString((lx + 7) * mm, Y(y - 2), "THE 120")
        c.setFont("SerifI", 8.5); c.setFillColorRGB(0.4, 0.4, 0.44)
        c.drawString((lx + 7) * mm, Y(y + 3), "Every photograph, and where to find it.")
        c.setFont("DIN", 16); c.setFillColorRGB(*INK)
        c.drawRightString((MX + CW) * mm, Y(y), str(starts[-1]))

    def index(self):
        self.chapter = None; self.acc = INK
        self.new_page(folio=False)
        c = self.c
        c.setFont("DIN", 60); c.setFillColorRGB(*INK)
        c.drawString(MX * mm, Y(36), "THE 120")
        spaced(c, MX, 45, "EVERY PHOTOGRAPH  ·  NUMBER  ·  PAGE", "SansB", 7, 2.5, GREY)
        order = sorted(self.order.items(), key=lambda kv: kv[1][0])
        cols, gap = 10, 2
        tw = (CW - gap * (cols - 1)) / cols
        rowh = tw + 6.2
        chap_of = {}
        for ci, ch in enumerate(PLAN):
            for pg in ch:
                for n in pg[1]: chap_of[n] = ci
        for k, (num, (idx, page)) in enumerate(order):
            r, col = divmod(k, cols)
            x, y = MX + col * (tw + gap), 54 + r * rowh
            img(c, num, x, y, tw, tw, dpi=300)
            c.setFillColorRGB(*hexc(CHAPTERS[chap_of[num]][2]))
            c.rect(x * mm, Y(y + tw, 0.9), tw * mm, 0.9 * mm, fill=1, stroke=0)
            c.setFont("DIN", 7.5); c.setFillColorRGB(*INK)
            c.drawString(x * mm, Y(y + tw + 4.3), f"{idx:03d}")
            c.setFillColorRGB(*GREY)
            c.drawRightString((x + tw) * mm, Y(y + tw + 4.3), f"p.{page}")

    def closing(self):
        self.new_page(folio=False)
        c = self.c
        c.setFont("DIN", 96); c.setFillColorRGB(*INK)
        c.drawString(MX * mm, Y(150), "SEE YOU")
        c.drawString(MX * mm, Y(182), "IN 2030.")
        c.setFillColorRGB(*hexc("#C9A227")); c.rect(MX * mm, Y(194, 2.2), 14 * mm, 2.2 * mm, fill=1, stroke=0)
        c.setFont("SerifI", 13); c.setFillColorRGB(0.3, 0.3, 0.34)
        c.drawString(MX * mm, Y(206), "Four years is a long time to wait.")

    def back(self):
        self.new_page(dark=True, folio=False)
        c = self.c
        gold = hexc("#C9A227")
        c.setFillColorRGB(*gold); c.rect(0, 0, PW, 7 * mm, fill=1, stroke=0)
        spaced(c, MX, 60, "FINAL WHISTLE", "SansB", 8.5, 3, gold)
        c.setFont("DIN", 150); c.setFillColorRGB(1, 1, 1)
        c.drawString((MX - 2) * mm, Y(112), "FULL")
        c.drawString((MX - 2) * mm, Y(160), "TIME.")
        c.setFont("SerifI", 14); c.setFillColorRGB(0.72, 0.73, 0.77)
        for i, ln in enumerate(["Thirty-nine days, three host nations, forty-eight teams.",
                                "One goal in the final. A hundred and twenty moments",
                                "worth keeping."]):
            c.drawString(MX * mm, Y(182 + i * 7), ln)
        # chapter colour bar = the 14 chapters as a match timeline
        x = MX
        for ch in CHAPTERS:
            w = CW / len(CHAPTERS)
            c.setFillColorRGB(*hexc(ch[2])); c.rect(x * mm, Y(232, 4), (w - 1) * mm, 4 * mm, fill=1, stroke=0)
            c.setFont("DIN", 9); c.setFillColorRGB(0.6, 0.62, 0.68)
            c.drawString(x * mm, Y(240), ch[0])
            x += w
        spaced(c, MX, 270, "120 MINUTES  ·  FIFA WORLD CUP 2026", "SansB", 7.5, 2.4, (0.55, 0.57, 0.62))

    def save(self):
        self.c.save()


def build(starts):
    b = Book()
    b.cover(); b.title_page(); b.contents(starts)
    real = []
    for i, (ch, pages) in enumerate(zip(CHAPTERS, PLAN)):
        nums = [n for pg in pages for n in pg[1]]
        b.opener(i, ch, nums); real.append(b.page)
        for pg in pages:
            kind, ns = pg[0], pg[1]
            q = pg[2] if len(pg) > 2 else None
            {"hero": lambda: b.L_hero(*ns), "stack": lambda: b.L_stack(*ns),
             "strip": lambda: b.L_strip(*ns), "grid": lambda: b.L_grid(*ns, q),
             "portrait": lambda: b.L_portrait(*ns, q=q), "duo": lambda: b.L_duo(*ns),
             "feature": lambda: b.L_feature(*ns), "poster": lambda: b.L_poster(*ns)}[kind]()
    b.index(); real.append(b.page)
    b.closing()
    b.back()
    b.save()
    return real, b.page

if __name__ == "__main__":
    starts, total = build([0] * 15)
    starts, total = build(starts)       # second pass fills in the contents page numbers
    print(OUT, total, "pages", starts)
