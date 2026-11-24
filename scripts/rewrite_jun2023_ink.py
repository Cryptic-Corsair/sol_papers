"""Recreate the June 2023 solved paper ink layer IN PLACE.

The original generator script for this paper is lost, so the fix works on the
built PDF itself:
  pass 1  drop old answer artwork that must not survive (fraction rules and
          one stray arrow), keeping crosses, arrows and graph lines
  pass 2  redact every old ink text span
  pass 3  write the new answers, 90 percent mark-scheme sentences linked with
          because / so / and, at the original row positions

Every factual line traces to WPH11_01_MS June 2023 (Pearson).
"""
import os
import shutil

import fitz

SRC = "/home/z/my-project/download/wph11-2023-june-solved.pdf"
BAK = "/home/z/my-project/work/backup-jun2023-solved.pdf"
TMP = "/home/z/my-project/work/jun2023-new.pdf"
MED = "/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf"
REG = "/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf"

INK = (0.078, 0.161, 0.522)
LIGHT = (0.439, 0.510, 0.741)

shutil.copy(SRC, BAK)
doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)


def near(c, ref, tol=0.05):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, ref))


def t(s):
    return ("t", s)


def sup_(s):
    return ("sup", s)


def sub_(s):
    return ("sub", s)


def fr(num, den):
    return ("frac", (num, den))


def W(seg, size):
    w = 0.0
    for k, s in seg:
        if k == "t":
            w += F.text_length(s, size)
        elif k in ("sup", "sub"):
            w += F.text_length(s, size * 0.62)
        elif k == "frac":
            w += max(W(s[0], 8.6), W(s[1], 8.6)) + 7
    return w


def draw_seg(page, x, base, seg, size, color, fname, ffile):
    for k, s in seg:
        if k == "t":
            page.insert_text((x, base), s, fontsize=size, fontname=fname,
                             fontfile=ffile, color=color)
            x += F.text_length(s, size)
        elif k == "sup":
            ss = size * 0.62
            page.insert_text((x, base - size * 0.35), s, fontsize=ss,
                             fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, ss)
        elif k == "sub":
            ss = size * 0.62
            page.insert_text((x, base + size * 0.25), s, fontsize=ss,
                             fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, ss)
        elif k == "frac":
            num, den = s
            nw, dw = W(num, 8.6), W(den, 8.6)
            bw = max(nw, dw)
            draw_seg(page, x + (bw - nw) / 2, base - 6.6, num, 8.6, color, fname, ffile)
            draw_seg(page, x + (bw - dw) / 2, base + 5.4, den, 8.6, color, fname, ffile)
            page.draw_line((x - 1.5, base - 2.6), (x + bw + 1.5, base - 2.6),
                           color=color, width=1.0)
            x += bw + 7
    return x


# ---------- pass 1: drop fraction-rule fills and the stray p07 arrow ----------
drops = {}
for pno, page in enumerate(doc):
    for d in page.get_drawings():
        r = d["rect"]
        is_rule = near(d.get("fill"), INK) and d["items"] and d["items"][0][0] == "re"
        is_arrow = (pno == 6 and near(d.get("color"), INK)
                    and 238 <= r.x0 and r.x1 <= 268 and 318 <= r.y0 and r.y1 <= 332)
        if is_rule or is_arrow:
            drops.setdefault(pno, []).append(
                fitz.Rect(r.x0 - 0.5, r.y0 - 0.5, r.x1 + 0.5, r.y1 + 0.5))
n_drops = sum(len(v) for v in drops.values())
for pno, rects in drops.items():
    page = doc[pno]
    for r in rects:
        page.add_redact_annot(r)
    page.apply_redactions(graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                          images=fitz.PDF_REDACT_IMAGE_NONE)
print(f"pass 1  dropped {n_drops} old artwork pieces")

# ---------- pass 2: redact every old ink text span ----------
n_text = 0
for page in doc:
    rects = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                f = s["font"].lower()
                if "wk" in f or "wenkai" in f:
                    x0, y0, x1, y1 = s["bbox"]
                    rects.append(fitz.Rect(x0 + 1.0, y0 + 1.0, x1 - 1.0, y1 - 1.0))
    for r in rects:
        page.add_redact_annot(r)
    if rects:
        page.apply_redactions(graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                              images=fitz.PDF_REDACT_IMAGE_NONE)
    n_text += len(rects)
print(f"pass 2  redacted {n_text} old ink text spans")
left = sum(1 for page in doc for b in page.get_text("dict")["blocks"]
           for l in b.get("lines", []) for s in l["spans"]
           if "wk" in s["font"].lower() or "wenkai" in s["font"].lower())
assert left == 0, f"{left} old ink spans survived"

# ---------- pass 3: new answers ----------
STYLE = {  # kind -> (fontfile, fontname, color, right limit, min size)
    "main":  (MED, "wkM", INK, 571, 10.0),
    "light": (REG, "wkR", LIGHT, 551, 8.8),
    "note":  (MED, "wkM", INK, 551, 8.5),
    "label": (MED, "wkM", INK, 571, 8.0),
}

LINES = [
    # Q1  MS: efficiency, energy and power are not vector quantities
    (1, 209.0, 300.0, 9.3, "note", [t("A, B and C are incorrect because efficiency, energy and")]),
    (1, 226.0, 300.0, 9.3, "note", [t("power are not vector quantities, so D")]),
    # Q2  MS: the force is not acting in the direction of motion
    (1, 545.0, 262.0, 9.3, "note", [t("work done = force × distance moved along the direction")]),
    (1, 562.0, 262.0, 9.3, "note", [t("of the force, so cos 40°, giving B")]),
    # Q3  MS: shorter wire gives less extension / thicker wire gives less extension
    (2, 183.0, 330.0, 9.3, "note", [t("a longer wire gives more extension and a thicker wire")]),
    (2, 200.0, 330.0, 9.3, "note", [t("gives less extension, so C")]),
    # Q4  MS: area under the graph
    (2, 648.0, 300.0, 9.3, "note", [t("work done = area under the graph, and the area is a")]),
    (2, 665.0, 300.0, 9.3, "note", [t("triangle, 0.5 × 0.30 × 2.5, so B")]),
    # Q5  MS: N3 pairs same magnitude / same time / same type, act on different objects
    (3, 127.0, 340.0, 9.3, "note", [t("N3 pairs have the same magnitude, act at the same")]),
    (3, 144.0, 340.0, 9.3, "note", [t("time and act on different objects, so A is not true")]),
    # Q6  MS: gradient gives g
    (3, 385.0, 300.0, 9.3, "note", [t("s = ½gt² so 2s/t² = g, and a graph of 2s against t²")]),
    (3, 402.0, 300.0, 9.3, "note", [t("has gradient g, giving B")]),
    # Q7  MS: use of v² = u² + 2as
    (3, 596.0, 280.0, 9.3, "note", [t("v² = u² + 2as, so a = (5² − 3²)/(2 × 15),")]),
    (3, 613.0, 280.0, 9.3, "note", [t("which gives D")]),
    # Q8  MS: KE gained is GPE lost and the height lost is 20 × sin 23°
    (4, 258.0, 290.0, 9.3, "note", [t("KE gained is GPE lost and the height lost is 20 m ×")]),
    (4, 275.0, 290.0, 9.3, "note", [t("sin 23°, so v² = 2 × g × 20 sin 23°, giving C")]),
    # Q9  MS: drag constant, viscosity decreases
    (4, 510.0, 395.0, 9.3, "note", [t("drag still balances the weight")]),
    (4, 527.0, 395.0, 9.3, "note", [t("and viscosity decreases, so B")]),
    # Q10  MS: two springs in series, 15 mm at 45 N
    (5, 428.0, 280.0, 9.3, "note", [t("in series each spring carries the same force, so")]),
    (5, 445.0, 280.0, 9.3, "note", [t("k = 2 × 45/15 in N mm"), sup_("−1"), t(", giving D")]),
    # Q11  MS: use of v² = u² + 2as with u = 0, substitutes a = 0.38 g, ratio 0.62
    (6, 273.7, 50.0, 11.5, "main", [t("v"), sup_("2"), t(" = u"), sup_("2"),
                                    t(" + 2as, and u = 0 for both rocks, so")]),
    (6, 301.9, 50.0, 11.5, "main", [t("v"), sub_("M"), sup_("2"), t(" = 2 × 0.38g × s and v"),
                                    sub_("E"), sup_("2"), t(" = 2 × g × s")]),
    (6, 330.1, 50.0, 11.5, "main", [t("(v"), sub_("M"), t("/v"), sub_("E"), t(")"), sup_("2"),
                                    t(" = 0.38, so v"), sub_("M"), t("/v"), sub_("E"),
                                    t(" = √0.38 = 0.62")]),
    (6, 414.6, 440.0, 11.5, "main", [t("0.62")]),
    # Q12(a)(i)  MS: initial gradient = 0, tangent horizontal
    (8, 111.9, 50.0, 11.5, "main", [t("the initial gradient is zero, so the tangent to the curve is horizontal at t = 0")]),
    # Q12(a)(ii)  MS: tangent at (1.5, 0.0), 14 m s−1 by graphical method
    (8, 206.2, 50.0, 11.5, "main", [t("tangent drawn at (1.5 s, 0.0 m)")]),
    (8, 234.4, 50.0, 11.5, "main", [t("along the tangent Δs = 10 m while Δt = 0.72 s")]),
    (8, 262.5, 50.0, 11.5, "main", [t("velocity = gradient = "), fr([t("Δs")], [t("Δt")]),
                                    t(" = 10 ÷ 0.72 = 14 m s"), sup_("−1"), t(" downwards")]),
    (8, 290.7, 440.0, 11.5, "main", [t("−14 m s"), sup_("−1")]),
    (8, 601.0, 252.0, 9.5, "label", [t("−14")]),
    (8, 396.0, 230.0, 9.5, "light", [t("[lines beyond 2.1 s are ignored]")]),
    (8, 412.0, 230.0, 9.5, "light", [t("or suvat with a = g gives v = 9.81 × 1.5 ≈ 14.7 m s"), sup_("−1")]),
    # Q13(a)  MS: Ek = ½mv² = 2.08 × 10⁹ J
    (9, 183.8, 50.0, 11.5, "main", [t("E"), sub_("k"), t(" = ½mv"), sup_("2"),
                                    t(" = 0.5 × 7.2 × 10"), sup_("5"), t(" × 76"), sup_("2")]),
    (9, 212.0, 50.0, 11.5, "main", [t("E"), sub_("k"), t(" = 2.08 × 10"), sup_("9"),
                                    t(" J ≈ 2.1 GJ, which is about 2 GJ")]),
    # Q13(b)  MS: W = P × t = 2.9 × 10⁹ J, D = 8.0 × 10⁸ J
    (9, 372.4, 50.0, 11.5, "main", [t("work input = P × t = 16 × 10"), sup_("6"),
                                    t(" × 180 = 2.9 × 10"), sup_("9"), t(" J")]),
    (9, 400.6, 50.0, 11.5, "main", [t("work done against air resistance = 2.9 × 10"), sup_("9"),
                                    t(" − 2.1 × 10"), sup_("9"), t(" = 8.0 × 10"), sup_("8"), t(" J")]),
    (9, 428.8, 54.0, 9.5, "light", [t("ecf from (a)")]),
    (9, 457.0, 440.0, 11.5, "main", [t("8.0 × 10"), sup_("8"), t(" J")]),
    # Q14  MS: resolve components, t = 2u/g = 6.02 s, sh = 134 m
    (10, 336.7, 50.0, 11.5, "main", [t("u"), sub_("v"), t(" = 37 sin 53° = 29.5 m s"), sup_("−1"),
                                     t("    u"), sub_("h"), t(" = 37 cos 53° = 22.3 m s"), sup_("−1")]),
    (10, 364.9, 50.0, 11.5, "main", [t("time up = time down, so t = "),
                                     fr([t("2 × 29.5")], [t("9.81")]), t(" = 6.02 s")]),
    (10, 393.1, 50.0, 11.5, "main", [t("horizontal distance = u"), sub_("h"),
                                     t("t = 22.3 × 6.02 = 134 m")]),
    (10, 421.3, 54.0, 9.5, "light", [t("allow 130 m to 134 m")]),
    (10, 562.1, 440.0, 11.5, "main", [t("134 m ≈ 130 m")]),
    (10, 197.0, 183.0, 8.0, "label", [t("u"), sub_("v")]),
    (10, 232.0, 158.0, 8.0, "label", [t("u"), sub_("h")]),
    # Q15(a)  MS: momentum conserved because no external forces, initial momentum zero,
    #         machine and ball have equal but opposite momenta
    (11, 209.0, 240.0, 8.0, "label", [t("2.9 kg × v (backwards)")]),
    (11, 316.1, 50.0, 11.5, "main", [t("no external forces act on the machine-ball system, so total momentum is conserved")]),
    (11, 344.3, 50.0, 11.5, "main", [t("the total momentum before the launch is zero")]),
    (11, 372.4, 50.0, 11.5, "main", [t("the momentum of the ball after the launch is not zero, so the machine and ball")]),
    (11, 400.6, 50.0, 11.5, "main", [t("have equal but opposite momenta, and the machine starts to move backwards")]),
    # Q15(b)  MS: 2.9v + 0.056 × 4.5 = 0 gives −0.087 m s−1
    (12, 163.8, 50.0, 11.5, "main", [t("p = mv and momentum is conserved, so 2.9v + 0.056 × 4.5 = 0")]),
    (12, 192.0, 50.0, 11.5, "main", [t("v = "), fr([t("−0.252")], [t("2.9")]),
                                     t(" = −0.087 m s"), sup_("−1"), t(" (backwards)")]),
    (12, 332.9, 440.0, 11.5, "main", [t("−0.087 m s"), sup_("−1")]),
    # Q16(a)  MS: flow around sphere must be laminar / not turbulent
    (13, 149.8, 50.0, 11.5, "main", [t("the flow of water around the bubble must be laminar (not turbulent)")]),
    # Q16(b)(i)  MS: upthrust = weight of displaced fluid = 5.19 × 10−7 N
    (13, 316.1, 50.0, 11.5, "main", [t("U = ρVg (upthrust = weight of displaced water)")]),
    (13, 344.3, 50.0, 11.5, "main", [t("U = 998 × 5.3 × 10"), sup_("−11"), t(" × 9.81 = 5.19 × 10"),
                                     sup_("−7"), t(" N ≈ 5 × 10"), sup_("−7"), t(" N")]),
    # Q16(b)(ii)  MS: V = 4/3πr³, F = 6πηrv, valid conclusion by comparison
    (13, 566.9, 50.0, 11.5, "main", [t("V = "), fr([t("4")], [t("3")]), t("πr"), sup_("3"),
                                     t(", so r = 2.33 × 10"), sup_("−4"), t(" m")]),
    (13, 595.0, 50.0, 11.5, "main", [t("at constant velocity the drag equals the upthrust, so if Stokes’ law applies F = 5.19 × 10"), sup_("−7"), t(" N")]),
    (13, 623.2, 50.0, 11.5, "main", [t("F = 6πηrv = 6π × 9.5 × 10"), sup_("−4"), t(" × 2.33 × 10"),
                                     sup_("−4"), t(" × 0.035 = 1.5 × 10"), sup_("−7"), t(" N")]),
    (13, 651.4, 50.0, 11.5, "main", [t("1.5 × 10"), sup_("−7"), t(" N ≠ 5.2 × 10"), sup_("−7"),
                                     t(" N, so Stokes’ law does not apply")]),
    (13, 679.6, 54.0, 9.5, "light", [t("valid conclusion by comparison of relevant student values (ecf from (b)(i))")]),
    # Q17(a)(i)  MS: F sin 33° = 260 N, F = 477 N
    (15, 470.0, 301.0, 8.0, "label", [t("F cos 33°")]),
    (15, 511.0, 252.0, 8.0, "label", [t("F sin 33°")]),
    (15, 618.5, 50.0, 11.5, "main", [t("the horizontal component of F balances the water force, so F sin 33° = 260 N")]),
    (15, 646.7, 50.0, 11.5, "main", [t("F = "), fr([t("260")], [t("sin 33°")]),
                                     t(" = 477 N ≈ 480 N, which is about 500 N")]),
    # Q17(a)(ii)  MS: vertical component 400 N, equate vertical forces, 2500 N
    (16, 149.8, 50.0, 11.5, "main", [t("vertical component of F is F cos 33° = 477 × cos 33° = 400 N")]),
    (16, 178.0, 50.0, 11.5, "main", [t("upthrust = weight of buoy + F cos 33°, and the upthrust is the 2.9 kN of displaced water")]),
    (16, 206.2, 50.0, 11.5, "main", [t("weight of buoy = 2900 − 400 = 2500 N")]),
    (16, 234.4, 54.0, 9.5, "light", [t("ecf from (a)(i)")]),
    (16, 290.7, 440.0, 11.5, "main", [t("2500 N")]),
    # Q17(b)  MS: horizontal component increases, vertical stays the same,
    #         F² = Fh² + Fv² so F increases, tan θ = Fh/Fv so θ increases
    (17, 185.0, 302.0, 8.0, "label", [t("θ bigger, F bigger")]),
    (17, 215.0, 301.0, 8.0, "label", [t("F cos θ")]),
    (17, 258.0, 222.0, 8.0, "label", [t("F sin θ")]),
    (17, 377.5, 50.0, 11.5, "main", [t("the horizontal component of F increases, to balance the larger force from the water")]),
    (17, 405.7, 50.0, 11.5, "main", [t("the vertical component F cos θ stays the same, because the upthrust and the weight of")]),
    (17, 433.9, 50.0, 11.5, "main", [t("the buoy do not change")]),
    (17, 462.1, 50.0, 11.5, "main", [t("F"), sup_("2"), t(" = F"), sub_("h"), sup_("2"), t(" + F"),
                                     sub_("v"), sup_("2"), t(" so F increases, and tan θ = F"),
                                     sub_("h"), t("/F"), sub_("v"), t(" so θ increases too")]),
    # Q18  MS indicative content IC1 to IC6
    (18, 188.0, 140.0, 8.0, "label", [t("air (backwards)")]),
    (18, 222.0, 336.0, 8.0, "label", [t("equal force forwards")]),
    (18, 391.7, 50.0, 11.5, "main", [t("the balloon pushes the air backwards out of the straw")]),
    (18, 419.9, 50.0, 11.5, "main", [t("by Newton’s third law, the air pushes the balloon forwards with an equal")]),
    (18, 448.1, 50.0, 11.5, "main", [t("force in the opposite direction")]),
    (18, 476.2, 50.0, 11.5, "main", [t("while this forward force is greater than the resistive forces (drag) on the")]),
    (18, 504.4, 50.0, 11.5, "main", [t("balloon, there is a resultant force forwards")]),
    (18, 532.6, 50.0, 11.5, "main", [t("by Newton’s second law, the resultant force causes the balloon to accelerate")]),
    (18, 560.8, 50.0, 11.5, "main", [t("as the speed increases the drag increases, so the resultant force falls and")]),
    (18, 588.9, 50.0, 11.5, "main", [t("the acceleration falls, until the resistive force equals the forward force")]),
    (18, 617.1, 50.0, 11.5, "main", [t("by Newton’s first law the resultant force is then zero, so the acceleration")]),
    (18, 645.3, 50.0, 11.5, "main", [t("is zero and the velocity is at its maximum")]),
    # Q19(a)  MS: ΔW = 6.6 × 10⁵ J, P = 9.4 × 10³ W, efficiency 0.47, input 2.0 × 10⁴ W
    (19, 419.1, 50.0, 11.5, "main", [t("useful work per lift is ΔW = FΔx = 4.4 × 10"), sup_("4"),
                                     t(" × 15 = 6.6 × 10"), sup_("5"), t(" J")]),
    (19, 445.0, 50.0, 11.5, "main", [t("useful output power = W/t = 6.6 × 10"), sup_("5"),
                                     t(" ÷ 70 = 9.4 × 10"), sup_("3"), t(" W")]),
    (19, 475.4, 50.0, 11.5, "main", [t("efficiency = useful power output ÷ total power input = 0.47, so input = 2.0 × 10"), sup_("4"), t(" W")]),
    (19, 616.3, 440.0, 11.5, "main", [t("2.0 × 10"), sup_("4"), t(" W")]),
    # Q19(b)(i)  MS: moments balance, cw from beam and load, acw from counterweight,
    #            increasing load distance increases cw moment, counterweight moves out
    (20, 153.0, 322.0, 8.0, "label", [t("W at 7.0 m")]),
    (20, 197.0, 352.0, 8.0, "label", [t("x = 22 m")]),
    (20, 371.1, 50.0, 11.5, "main", [t("take moments about the tower, where for balance the total clockwise moment equals")]),
    (20, 399.3, 50.0, 11.5, "main", [t("the total anticlockwise moment")]),
    (20, 427.4, 50.0, 11.5, "main", [t("the total clockwise moment is due to the load and the beam, and the total")]),
    (20, 455.6, 50.0, 11.5, "main", [t("anticlockwise moment is due to the counterweight")]),
    (20, 483.8, 50.0, 11.5, "main", [t("moving the load away from the tower increases its moment arm, so the clockwise")]),
    (20, 512.0, 50.0, 11.5, "main", [t("moment grows, so the counterweight must be moved further from the tower")]),
    (20, 540.2, 50.0, 11.5, "main", [t("to make its anticlockwise moment grow enough to rebalance the crane")]),
    # Q19(b)(ii)  MS: moments equation, x = 15.2 m < 22.0 m so topple
    (21, 180.3, 50.0, 11.5, "main", [t("the beam’s weight acts at its centre of gravity, 7.0 m from the tower on the load side")]),
    (21, 208.4, 50.0, 11.5, "main", [t("total anticlockwise moment = 1.1 × 10"), sup_("5"),
                                     t(" × 8.0 = 8.8 × 10"), sup_("5"), t(" N m")]),
    (21, 236.6, 50.0, 11.5, "main", [t("at the greatest load distance x, 3.0 × 10"), sup_("4"),
                                     t(" × 7.0 + 4.4 × 10"), sup_("4"), t(" x = 8.8 × 10"), sup_("5")]),
    (21, 264.8, 50.0, 11.5, "main", [t("x = "), fr([t("8.8 × 10"), sup_("5"), t(" − 2.1 × 10"), sup_("5")],
                                                   [t("4.4 × 10"), sup_("4")]), t(" = 15.2 m")]),
    (21, 293.0, 50.0, 11.5, "main", [t("the beam reaches 22 m from the tower, and 15.2 m < 22.0 m, so the crane would topple before")]),
    (21, 321.1, 50.0, 11.5, "main", [t("the load reached the end")]),
    (21, 349.3, 54.0, 9.5, "light", [t("or for the load at 22 m, clockwise moment = 4.4 × 10"), sup_("4"),
                                     t(" × 22 + 2.1 × 10"), sup_("5"), t(" = 1.18 × 10"), sup_("6"),
                                     t(" N m > 8.8 × 10"), sup_("5"), t(" N m")]),
    # Q20(a)  MS: stress value at which sudden or large plastic deformation occurs
    (22, 128.0, 300.0, 8.0, "label", [t("a = 2.1 m s"), sup_("−2")]),
    (22, 158.0, 271.0, 8.0, "label", [t("T")]),
    (22, 304.0, 274.0, 8.0, "label", [t("W = mg")]),
    (22, 422.0, 50.0, 11.5, "main", [t("the stress at which the material begins to undergo sudden, large plastic deformation")]),
    # Q20(b)(i)  MS: tension greater than weight, so resultant force upwards
    (22, 568.4, 50.0, 11.5, "main", [t("the tension from the cable is greater than the actor’s weight")]),
    (22, 596.6, 50.0, 11.5, "main", [t("so there is a resultant force upwards, and by ΣF = ma he accelerates upwards")]),
    # Q20(b)(ii)  MS: W = 755 N, T − 755 = 77 × 2.1, T = 917 N
    (23, 149.8, 50.0, 11.5, "main", [t("W = mg = 77 × 9.81 = 755 N")]),
    (23, 178.0, 50.0, 11.5, "main", [t("ΣF = ma, so T − 755 = 77 × 2.1")]),
    (23, 206.2, 50.0, 11.5, "main", [t("T = 162 + 755 = 917 N, which is about 920 N")]),
    # Q20(b)(iii)  MS: A = 4.54 × 10−5 m², σ = 2.0 × 10⁷ Pa, allowed 3.75 × 10⁷ Pa, safe
    (23, 471.0, 50.0, 11.5, "main", [t("A = "), fr([t("πd"), sup_("2")], [t("4")]), t(" = "),
                                     fr([t("π × (7.6 × 10"), sup_("−3"), t(")"), sup_("2")], [t("4")]),
                                     t(" = 4.54 × 10"), sup_("−5"), t(" m"), sup_("2")]),
    (23, 499.1, 50.0, 11.5, "main", [t("σ = "), fr([t("F")], [t("A")]), t(" = "),
                                     fr([t("917")], [t("4.54 × 10"), sup_("−5")]),
                                     t(" = 2.0 × 10"), sup_("7"), t(" Pa")]),
    (23, 527.3, 50.0, 11.5, "main", [t("allowed stress = 0.15 × 2.5 × 10"), sup_("8"),
                                     t(" = 3.75 × 10"), sup_("7"), t(" Pa")]),
    (23, 555.5, 50.0, 11.5, "main", [t("2.0 × 10"), sup_("7"), t(" Pa < 3.75 × 10"), sup_("7"),
                                     t(" Pa, and the stress is about 8% of the yield stress, so it is safe")]),
    (23, 583.7, 54.0, 9.5, "light", [t("using 920 N gives 2.03 × 10"), sup_("7"),
                                     t(" Pa, which gives the same conclusion")]),
    # Q20(c)  MS: greater area so greater force, smaller Young modulus so greater strain,
    #         greater extension, more work done to break
    (24, 239.8, 50.0, 11.5, "main", [t("the new cable has a greater cross-sectional area with the same breaking stress, so a greater")]),
    (24, 268.0, 50.0, 11.5, "main", [t("force is needed to break it")]),
    (24, 296.1, 50.0, 11.5, "main", [t("its material has a lower Young modulus, so for the same stress the strain is greater")]),
    (24, 324.3, 50.0, 11.5, "main", [t("over the same length, the greater strain means a greater extension at the breaking point")]),
    (24, 352.5, 50.0, 11.5, "main", [t("both the force and the extension at breaking are larger, so the work done to break the new cable")]),
    (24, 380.7, 50.0, 11.5, "main", [t("is greater, and the work done is the area under its force-extension graph")]),
]

# glyph check before drawing
missing = set()
for _pg, _y, _x, _sz, _kind, segs in LINES:
    stack = list(segs)
    while stack:
        k, s = stack.pop()
        if k == "frac":
            stack.extend(s[0] + s[1])
            continue
        for ch in s:
            if ch != " " and not F.has_glyph(ord(ch)):
                missing.add(ch)
assert not missing, f"missing glyphs {missing}"

warn = []
for pg, y, x, size, kind, segs in LINES:
    ffile, fname, color, limit, minsize = STYLE[kind]
    w = W(segs, size)
    while x + w > limit and size > minsize:
        size = round(size - 0.3, 1)
        w = W(segs, size)
    if x + w > limit:
        warn.append((pg + 1, y, round(x + w, 1)))
    draw_seg(doc[pg], x, y, segs, size, color, fname, ffile)

print(f"pass 3  wrote {len(LINES)} new ink lines")
if warn:
    print("WIDTH WARNINGS (page, y, end x)")
    for w_ in warn:
        print("  ", w_)
doc.save(TMP, garbage=4, deflate=True)
os.replace(TMP, SRC)
print("saved", SRC)
