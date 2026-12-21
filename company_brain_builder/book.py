"""Offline brand book. Only approved artwork is placed in the document."""

from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from .render import contrast


def render_pdf(data, audit, root):
    fonts = Path(__file__).with_name("fonts")
    for face, filename in [("Display", "SpaceGrotesk_700Bold.ttf"), ("Body", "Manrope_400Regular.ttf")]:
        fm.registerFont(TTFont(face, str(fonts / filename)))
    b = data["brand"]
    pl = data["meta"]["locale"] == "pl"

    def tr(a, b):
        return a if pl else b

    demo = any(s["type"] == "DEMO" for s in data["sources"])
    name = b["name"]
    c = Canvas(str(root / "COMPANY_BRAIN.pdf"), pagesize=(960, 600), pageCompression=1, invariant=1)
    c.setTitle(name + " | Company Brain")
    c.setAuthor("Company Brain Builder")
    ink, paper = "#08171B", "#F4F7F2"
    palette = {a["role"]: a["hex"] for a in b["palette"]}
    accent = palette.get("accent", palette.get("primary", "#B2E8EA"))

    def readable(bg):
        return ink if contrast(bg, ink) > contrast(bg, paper) else paper

    approved = [a for a in b["assets"] if a["permission"] == "APPROVED"]
    logos = [a for a in approved if a["kind"] == "LOGO"]
    photos = [a for a in approved if a["kind"] in ("PHOTO", "ILLUSTRATIVE")]
    missing = tr("Do uzupełnienia", "Pending review")

    def rect(x, y, w, h, col):
        c.setFillColor(HexColor(col))
        c.rect(x, 600 - y - h, w, h, fill=1, stroke=0)

    def label(x, y, text, size=14, width=840, color=None, face="Body", rows=1):
        col = color or fg
        c.setFillColor(HexColor(col))
        c.setFont(face, size)
        words = str(missing if text is None or text == "" else text).split()
        lines = []
        line = ""
        for word in words:
            if fm.stringWidth((line + " " + word).strip(), face, size) > width and line:
                lines.append(line)
                line = ""
            while fm.stringWidth(word, face, size) > width:
                i = max(1, int(len(word) * width / fm.stringWidth(word, face, size)) - 1)
                while i > 1 and fm.stringWidth(word[:i], face, size) > width:
                    i -= 1
                lines.append(word[:i])
                word = word[i:]
            line = (line + " " + word).strip()
        lines.append(line)
        if len(lines) > rows:
            lines = lines[:rows]
            while lines[-1] and fm.stringWidth(lines[-1] + "…", face, size) > width:
                lines[-1] = lines[-1][:-1]
            lines[-1] += "…"
        for i, line in enumerate(lines):
            c.drawString(x, 600 - y - i * size * 1.29, line)

    def image(asset, x, y, w, h, contain=False):
        obj = ImageReader(str(root / asset["path"]))
        iw, ih = obj.getSize()
        k = (min if contain else max)(w / iw, h / ih)
        c.saveState()
        path = c.beginPath()
        path.rect(x, 600 - y - h, w, h)
        c.clipPath(path, stroke=0)
        c.drawImage(obj, x + (w - iw * k) / 2, 600 - y - (h + ih * k) / 2, iw * k, ih * k, mask="auto")
        c.restoreState()

    def photo(i, x, y, w, h):
        if photos:
            image(photos[i % len(photos)], x, y, w, h)
        else:
            rect(x, y, w, h, accent)
            label(x + 24, y + h * 0.58, name, min(64, h * 0.32), w - 48, readable(accent), "Display")

    fg = paper

    def page(n, title, bg=paper):
        nonlocal fg
        if n > 1:
            c.showPage()
        fg = readable(bg)
        rect(0, 0, 960, 600, bg)
        rect(42, 30, 16, 10, accent if contrast(accent, bg) > 2 else fg)
        label(68, 40, name, 13, 210, face="Display")
        label(320, 40, title.upper(), 12, 440, face="Display")
        label(854, 40, f"{n:02}   /   12", 12, 95)
        rect(42, 555, 876, 0.6, fg)
        note = tr("DEMO  /  FIKCYJNA MARKA", "DEMO  /  FICTIONAL BRAND") if demo else tr("DOKUMENT WEWNĘTRZNY", "INTERNAL DOCUMENT")
        if any(a["kind"] == "ILLUSTRATIVE" for a in photos):
            note += tr("    +    WIZUALIZACJE", "    +    ILLUSTRATIONS")
        label(42, 578, note, 10, 520)
        label(590, 578, b["status"] + "    /    " + audit["as_of"], 10, 255)
        label(854, 578, "CB    3.2", 10, 86)

    def title(t, w=860):
        label(42, 126, t, 46, w, face="Display")

    def block(x, y, w, head, text, rows=3):
        label(x, y, head, 19, w, face="Display")
        label(x, y + 30, text, 15, w, rows=rows)

    def cols(items, y=341):
        for i, (head, body) in enumerate(items[:3] or [(missing, "COMPANY_BRAIN.md")]):
            x = 42 + i * 298
            rect(x, y, 274, 1, fg)
            label(x, y + 30, "0" + str(i + 1), 14, 80, face="Display")
            block(x, y + 69, 274, head, body, 5)

    page(1, tr("Księga marki", "Brand book"), ink)
    if logos:
        image(logos[0], 35, 61, 310, 80, True)
    else:
        label(42, 125, name, 58, 345, face="Display")
    label(410, 114, b.get("tagline"), 28, 504, face="Display")
    photo(0, 42, 164, 876, 366)
    page(2, tr("Profil firmy", "Company profile"))
    title(tr("Kim jesteśmy", "Who we are"))
    profile = next((f["value"] for f in data["facts"] if f["category"] == "identity" and f["id"] in audit["allowed_claim_ids"]), b["positioning"])
    label(42, 202, profile, 28, 408, face="Display", rows=6)
    photo(2, 495, 90, 423, 440)
    label(42, 461, "  /  ".join(b["tone"]), 18, 410, rows=3)
    page(3, tr("Oferta", "Offer"), ink)
    title(tr("Co oferujemy", "What we offer"))
    photo(1, 42, 155, 876, 165)
    allowed = set(audit["allowed_claim_ids"])
    facts = [(f["label"], f["value"]) for f in data["facts"] if f["id"] in allowed and f["category"] in ("offer", "sales", "operations")]
    cols(facts)
    page(4, tr("Odbiorcy i ich potrzeby", "Audience and needs"))
    title(tr("Dla kogo?", "Who is it for?"))
    for i, a in enumerate(data.get("audience", [])[:2] or [{"name": missing, "description": missing, "status": "?"}]):
        x = 42 + 447 * i
        bg = ink if i == 0 else accent
        rect(x, 168, 429, 357, bg)
        color = readable(bg)
        label(x + 23, 206, a["status"], 12, 370, color)
        label(x + 23, 268, a["name"], 25, 380, color, "Display")
        label(x + 23, 308, a["description"], 17, 380, color, rows=3)
        label(x + 23, 423, " ".join(a.get("objections", [])), 23, 380, color, "Display", 3)
    page(5, tr("Pozycjonowanie", "Positioning"), ink)
    title(tr("Na tle konkurencji", "Market context"))
    label(42, 200, b["positioning"], 23, 815, rows=4)
    cols([(a["name"], a["positioning"] + " " + " ".join(a.get("strengths", [])[:1])) for a in data.get("competitors", [])])
    page(6, tr("Identyfikacja wizualna", "Visual identity"))
    title(tr("Znak marki", "Brand mark"))
    rect(42, 163, 876, 245, ink)
    if logos:
        image(logos[0], 197, 195, 566, 180, True)
    else:
        label(80, 305, tr("Brak zatwierdzonego logo", "No approved logo"), 34, 800, paper, "Display")
    label(42, 460, b["logo_rules"], 20, 845, rows=3)
    page(7, tr("Identyfikacja wizualna", "Visual identity"))
    title(tr("Paleta kolorów", "Colour palette"))
    swatches = b["palette"][:6]
    for i, s in enumerate(swatches):
        w = 876 / len(swatches)
        x = 42 + w * i
        rect(x, 163, w, 302, s["hex"])
        label(x + 12, 205, s["name"], 16, w - 24, readable(s["hex"]), "Display", 2)
        label(x + 12, 442, s["hex"], 17, w - 24, readable(s["hex"]), "Display")
        label(x + 12, 498, s["role"].upper(), 12, w - 24)
    if not swatches:
        label(42, 230, missing, 24)
    page(8, tr("Typografia", "Typography"), ink)
    t = b["typography"]
    label(42, 272, "Aa", 182, 395, accent if contrast(ink, accent) > 3 else paper, "Display")
    label(420, 174, t["headline"], 30, 483, face="Display")
    label(420, 218, t["headline_sample"], 27, 480, face="Display", rows=3)
    rect(42, 326, 876, 1, paper)
    label(42, 390, t["body"], 25, 365)
    label(420, 383, t["body_sample"], 19, 478, rows=5)
    label(42, 521, tr("Podgląd w PDF", "PDF preview") + "   /   Space Grotesk Bold + Manrope Regular", 12)
    page(9, tr("Język marki", "Voice"), accent)
    title(tr("Jak mówimy", "How we speak"))
    label(42, 219, "   /   ".join(b["tone"]), 31, 864, face="Display", rows=2)
    cols([(tr("Stosuj", "Use"), " ".join(b["do"])), (tr("Unikaj", "Avoid"), " ".join(b["dont"])), (tr("Zaproś do działania", "Next step"), "  /  ".join(b["ctas"]))])
    page(10, tr("Zdjęcia i wideo", "Photography and video"), ink)
    photo(2, 42, 79, 876, 281)
    block(42, 408, 407, tr("Kadr", "Composition"), b["photo_direction"], 4)
    block(498, 408, 410, tr("Ruch", "Motion"), b["motion_direction"], 4)
    page(11, tr("Plan komunikacji", "Content plan"))
    title(tr("Tematy do publikacji", "Editorial ideas"))
    for i in range(3):
        photo(i, 42 + 298 * i, 168, 274, 151)
    cols([(p["name"], p["why"] + " " + " ".join(p.get("examples", [])[:1])) for p in data.get("content", {}).get("pillars", [])])
    page(12, tr("Rekomendacje i decyzje", "Recommendations and decisions"), ink)
    title(tr("Kolejny krok", "Next step"))
    action = next(iter(data["opportunities"]), {})
    block(42, 206, 450, action.get("title"), action.get("next_step"), 5)
    block(42, 396, 450, tr("Otwarte pytania", "Open questions"), " ".join(data["open_questions"]), 5)
    rect(544, 158, 374, 366, accent)
    color = readable(accent)
    label(570, 213, tr("Gotowość bazy", "Readiness"), 20, 310, color)
    label(570, 312, str(audit["score"]["total"]) + "/100", 64, 320, color, "Display")
    label(570, 377, tr("Zatwierdzone fakty", "Approved claims") + "   /   " + str(len(allowed)), 17, 310, color)
    label(570, 443, tr("Pełne dane i źródła", "Full data and sources"), 15, 310, color)
    label(570, 480, "COMPANY_BRAIN.md", 20, 310, color, "Display")
    c.save()
