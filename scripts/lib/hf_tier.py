"""Tier-list layers for HyperFrames (2026-12-03, fvei), after two reference Shorts the owner chose: the speaker above, a tier
board below, an icon flying into its rank, short phrases between them. Here the board is one continuous 3D film.

TierFilm  one full-length vertical film whose board rests in the lower part of the frame. It covers the whole frame
          during `full` windows and otherwise only the lower part, with a soft top edge, so the speaker shows above.
          p: src, full [[from, to], ...] (frames), y (0-1, top edge at rest), soft (px)
TierName  the tool's name, then its rank, large, over a full-screen film. p: name, rank, rank_at, col, y,
          letters (optional: the name flips in letter by letter and the rank stamps in at an angle)
TierCap   a short phrase on one line; words rise in on their spoken frames, key words in the rank colour.
          p: words [[text, at, is_key], ...], col, y, size
Pop3D     a 3D icon render that swings in beside the speaker's head, floats and spins out.
          p: icon (assets/icons3d/<icon>_color.png), x, y (0-1), size, dir (1 or -1)
Numbers are STARTING DEFAULTS chosen on stills."""
from __future__ import annotations

import html

ETH = "'Noto Sans Ethiopic', 'Unbounded', sans-serif"


def _scene(*a):
    from .hf_design import scene_file
    return scene_file(*a, transparent=True)


def ov_tierfilm(cx, cid: str, dur: float, p: dict) -> str:
    from .hf_reel import _vid
    fr, H = 1 / cx.fps, cx.H
    soft = p.get("soft", 110)
    rest, up = p.get("y", 0.4) * H, -soft - 4
    mask = f"linear-gradient(to bottom, transparent 0, #000 {soft}px)"
    css = (f"#{cid}-w {{ position: absolute; left: 0; top: 0; width: {cx.W}px; height: {H + soft + 8}px; overflow: hidden; -webkit-mask-image: {mask}; mask-image: {mask}; }}\n"
           f"#{cid}-i {{ position: absolute; left: 0; top: 0; width: {cx.W}px; height: {H}px; }}")
    body = f'<div id="{cid}-w"><div id="{cid}-i">' + _vid(f"{cid}-v", f"assets/objects/{p['src']}", 0, dur, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover") + "</div></div>"
    first = bool(p["full"]) and p["full"][0][0] <= 0
    js = [f'tl.set("#{cid}-w", {{ y: {up if first else rest:.0f} }}, 0);', f'tl.set("#{cid}-i", {{ y: {-(up if first else rest):.0f} }}, 0);']

    def move(a, b, t, d, ease):     # the inner film moves the other way, so the picture itself never moves
        for el, s in (("w", 1), ("i", -1)):
            js.append(f'tl.fromTo("#{cid}-{el}", {{ y: {s * a:.0f} }}, {{ y: {s * b:.0f}, duration: {d * fr:.3f}, ease: "{ease}", immediateRender: false }}, {t * fr:.3f});')
    for a, b in p["full"]:
        if a > 0:
            move(rest, up, a, 8, "power3.inOut")
        if b * fr < dur - 0.2:
            move(up, rest, b - 10, 10, "power3.inOut")
    return _scene(cx, cid, H, css, body, "\n".join(js))


def ov_tiername(cx, cid: str, dur: float, p: dict) -> str:
    fr = 1 / cx.fps
    ra, end = p["rank_at"] * fr, max(0.1, dur - 4 * fr)
    size = min(128, 0.84 * cx.W / max(1, len(p["name"]) * 0.80))
    css = (f"#{cid}-g {{ position: absolute; left: 0; top: 0; width: {cx.W}px; height: {0.36 * cx.H:.0f}px; background: linear-gradient(to bottom, rgba(0,20,11,0.97) 0, rgba(0,20,11,0.94) 62%, rgba(0,20,11,0) 100%); }}\n"
           f"#{cid}-b {{ position: absolute; left: 0; width: {cx.W}px; top: {p.get('y', 0.14) * cx.H:.0f}px; text-align: center; font-family: 'Unbounded', sans-serif; font-weight: 800; perspective: 900px; }}\n"
           f"#{cid}-n {{ font-size: {size:.0f}px; line-height: 1.1; color: #F6F2E6; text-shadow: 0 10px 40px rgba(0,0,0,0.7); }}\n"
           f"#{cid}-r {{ display: inline-block; font-size: 92px; line-height: 1.2; color: {p['col']}; text-shadow: 0 4px 0 #00180D, 0 10px 34px rgba(0,0,0,0.7); }}")
    name = "".join(f'<span style="display:inline-block;white-space:pre">{html.escape(c)}</span>' for c in p["name"]) if p.get("letters") else html.escape(p["name"])
    js = [f'tl.fromTo("#{cid}-g", {{ opacity: 0 }}, {{ opacity: 1, duration: {6 * fr:.3f} }}, 0);', f'tl.to("#{cid}-g", {{ opacity: 0, duration: {4 * fr:.3f} }}, {end:.3f});',
          (f'tl.fromTo("#{cid}-n span", {{ opacity: 0, y: 90, rotationX: -95, scale: 0.6 }}, {{ opacity: 1, y: 0, rotationX: 0, scale: 1, duration: {10 * fr:.3f}, '
           f'ease: "back.out(2.2)", stagger: {1.2 * fr:.3f} }}, 0);' if p.get("letters") else
           f'tl.fromTo("#{cid}-n", {{ opacity: 0, y: 70, rotationX: -70 }}, {{ opacity: 1, y: 0, rotationX: 0, duration: {9 * fr:.3f}, ease: "back.out(1.5)" }}, 0);'),
          f'tl.set("#{cid}-r", {{ opacity: 0 }}, 0);',
          f'tl.fromTo("#{cid}-r", {{ opacity: 0, scale: 2.4, rotation: {-14 if p.get("letters") else 0}, filter: "blur(12px)" }}, {{ opacity: 1, scale: 1, rotation: 0, filter: "blur(0px)", duration: {6 * fr:.3f}, ease: "power4.in", immediateRender: false }}, {max(0, ra - 2 * fr):.3f});',
          f'tl.to("#{cid}-b", {{ opacity: 0, y: -60, duration: {4 * fr:.3f}, ease: "power2.in" }}, {end:.3f});']
    return _scene(cx, cid, cx.H, css, f'<div id="{cid}-g"></div><div id="{cid}-b"><div id="{cid}-n">{name}</div><div id="{cid}-r">{html.escape(p["rank"])}</div></div>', "\n".join(js))


def ov_tiercap(cx, cid: str, dur: float, p: dict) -> str:
    fr = 1 / cx.fps
    chars = sum(len(w[0]) for w in p["words"]) + 0.4 * (len(p["words"]) - 1)
    size = min(p.get("size", 104), 0.9 * cx.W / max(1, chars * 0.74))
    spans, js = [], []
    for i, (t, at, key) in enumerate(p["words"]):
        spans.append(f'<span id="{cid}-{i}" class="{"k" if key else ""}">{html.escape(t)}</span>')
        js.append(f'tl.fromTo("#{cid}-{i}", {{ opacity: 0, y: 30, scale: {1.35 if key else 0.9} }}, {{ opacity: 1, y: 0, scale: 1, duration: {5 * fr:.3f}, ease: "back.out(1.8)" }}, {at * fr:.3f});')
    css = (f"#{cid}-b {{ position: absolute; left: 0; width: {cx.W}px; top: {p.get('y', 0.455) * cx.H:.0f}px; transform: translateY(-50%); display: flex; justify-content: center; gap: 22px; "
           f"font-family: {ETH}; font-weight: 900; font-size: {size:.0f}px; line-height: 1.2; white-space: nowrap; }}\n"
           f"#{cid}-b span {{ display: inline-block; color: #FFFFFF; -webkit-text-stroke: 10px #00180D; paint-order: stroke fill; text-shadow: 0 8px 22px rgba(0,0,0,0.65); }}\n"
           f"#{cid}-b .k {{ color: {p['col']}; }}")
    return _scene(cx, cid, cx.H, css, f'<div id="{cid}-b">{"".join(spans)}</div>', "\n".join(js))


def ov_pop3d(cx, cid: str, dur: float, p: dict) -> str:
    fr, s, d = 1 / cx.fps, p.get("size", 270), p.get("dir", 1)
    css = (f"#{cid}-b {{ position: absolute; left: {p['x'] * cx.W - s / 2:.0f}px; top: {p['y'] * cx.H - s / 2:.0f}px; width: {s}px; height: {s}px; perspective: 800px; }}\n"
           f"#{cid}-b img {{ width: 100%; height: 100%; object-fit: contain; filter: drop-shadow(0 22px 26px rgba(0,0,0,0.5)); }}")
    end = max(0.2, dur - 6 * fr)
    js = [f'tl.fromTo("#{cid}-m", {{ scale: 0, rotationY: {-200 * d}, rotation: {30 * d}, y: 80 }}, {{ scale: 1, rotationY: 0, rotation: {-4 * d}, y: 0, duration: {14 * fr:.3f}, ease: "back.out(1.6)" }}, 0);',
          f'tl.fromTo("#{cid}-f", {{ y: 0, rotation: 0 }}, {{ y: -22, rotation: {7 * d}, duration: {end:.3f}, ease: "sine.inOut" }}, 0);',
          f'tl.to("#{cid}-m", {{ scale: 0, rotationY: {160 * d}, duration: {6 * fr:.3f}, ease: "back.in(1.4)" }}, {end:.3f});']
    return _scene(cx, cid, cx.H, css, f'<div id="{cid}-b"><div id="{cid}-f"><div id="{cid}-m"><img src="assets/icons3d/{p["icon"]}_color.png" alt=""></div></div></div>', "\n".join(js))


OVERLAYS = {"TierFilm": ov_tierfilm, "TierName": ov_tiername, "TierCap": ov_tiercap, "Pop3D": ov_pop3d}
