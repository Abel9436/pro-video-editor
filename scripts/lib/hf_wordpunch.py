"""Kinetic captions for HyperFrames (2026-12-02, haku v3).

KineticCap  a short phrase, each word entering on its spoken frame: small words swing up from a hinge in 3D, the key
            word slams in large on its own row, extruded in the tool's colour; the block pushes slowly toward the
            viewer, then snaps away.
            p: words [[text, at], ...] (at = frames from the overlay start), key (index), col, deep (extrusion colour),
            y (0-1, centre), size (px, key word), font, small_font.
Sizes and timings are STARTING DEFAULTS chosen on stills."""
from __future__ import annotations

import html


def ov_kineticcap(cx, cid: str, dur: float, p: dict) -> str:
    from .hf_design import scene_file
    fr, W = 1 / cx.fps, cx.W
    words, key = p["words"], p.get("key")
    col, deep = p.get("col", "#FFFFFF"), p.get("deep", "#013220")
    font = p.get("font", "'Bela Bereka', 'Unbounded', sans-serif")
    ktxt = words[key][0] if key is not None else ""
    size = min(p.get("size", 190), 0.86 * W / max(1, len(ktxt) * 0.82 + 0.2))
    ss = p.get("small", 92)
    rows: list[list[int]] = [[]]
    for i, _ in enumerate(words):
        if i == key:
            rows += [[i], []]
        else:
            rows[-1].append(i)
    body, js = [], []
    for r in [r for r in rows if r]:
        spans = []
        for i in r:
            k = i == key
            spans.append(f'<span id="{cid}-w{i}" class="{"k" if k else "s"}">{html.escape(str(words[i][0]))}</span>')
            t = words[i][1] * fr
            js.append(f'tl.set("#{cid}-w{i}", {{ opacity: 0 }}, 0);')
            if k:
                js.append(f'tl.fromTo("#{cid}-w{i}", {{ opacity: 0, scale: 2.1, rotationX: 35, rotation: -5, filter: "blur(14px)" }}, '
                          f'{{ opacity: 1, scale: 1, rotationX: 0, rotation: 0, filter: "blur(0px)", duration: {8 * fr:.3f}, ease: "back.out(1.5)", immediateRender: false }}, {t:.3f});')
            else:
                js.append(f'tl.fromTo("#{cid}-w{i}", {{ opacity: 0, y: 46, rotationX: -85 }}, '
                          f'{{ opacity: 1, y: 0, rotationX: 0, duration: {6 * fr:.3f}, ease: "back.out(1.7)", immediateRender: false }}, {t:.3f});')
        body.append(f'<div class="row">{"".join(spans)}</div>')
    end = max(0.1, dur - 3 * fr)
    js.append(f'tl.fromTo("#{cid}-b", {{ scale: 1 }}, {{ scale: 1.07, duration: {end:.3f}, ease: "none" }}, 0);')
    js.append(f'tl.to("#{cid}-b", {{ scale: 1.25, opacity: 0, duration: {3 * fr:.3f}, ease: "power2.in" }}, {end:.3f});')
    ext = ", ".join(f"0 {n}px 0 {deep}" for n in range(1, 11))
    css = (f"#{cid}-a {{ position: absolute; inset: 0; perspective: 900px; }}\n"
           f"#{cid}-b {{ position: absolute; left: 0; width: {W}px; top: {p.get('y', 0.74) * cx.H:.0f}px; transform-origin: 50% 0; }}\n"
           f"#{cid}-i {{ transform: translateY(-50%); }}\n"
           f"#{cid}-a .row {{ display: flex; flex-wrap: wrap; justify-content: center; column-gap: 26px; padding: 0 60px; font-family: {font}; perspective: 900px; }}\n"
           f"#{cid}-a span {{ display: inline-block; white-space: nowrap; line-height: 1.12; transform-origin: 50% 100%; }}\n"
           f"#{cid}-a .s {{ font-size: {ss}px; color: #FFFFFF; text-shadow: 0 5px 0 rgba(1,30,18,0.9), 0 8px 26px rgba(0,0,0,0.7); }}\n"
           f"#{cid}-a .k {{ font-size: {size:.0f}px; color: {col}; text-shadow: {ext}, 0 20px 40px rgba(0,0,0,0.65); margin-bottom: 14px; }}")
    return scene_file(cx, cid, cx.H, css, f'<div id="{cid}-a"><div id="{cid}-b"><div id="{cid}-i">{"".join(body)}</div></div></div>', "\n".join(js), transparent=True)


OVERLAYS = {"KineticCap": ov_kineticcap}
