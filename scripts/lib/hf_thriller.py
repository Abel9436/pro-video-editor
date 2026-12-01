"""Thriller grammar for HyperFrames (2026-12-01, fuoq edit): glitch captions and a threat tint.

GlitchCap  one phrase: small lead words, then the key word huge in a blocky display face. The key word lands through
           an RGB split (red and cyan copies offset, jittering 5 frames, then locked), a white flash on its letters and
           a scanline flicker; it holds with a slow drift and leaves by slicing sideways. Danger words red, safe green.
           p: lead [text, at], hero [text, at], tail [text, at] (at in frames from the overlay start), color, y (0-1),
           size (px), font (CSS family for the hero), x (0-1, default 0.5).
Tint       a full-frame colour wash with scanlines and a pulsing edge vignette (danger red / safe green), for the
           stretch of a video where the threat is on screen. p: color, alpha (0-1), pulse (seconds per beat, 0 = none).
Timings are STARTING DEFAULTS chosen on stills.
"""
from __future__ import annotations

import html


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def ov_glitchcap(cx, cid: str, dur: float, p: dict) -> str:
    from .hf_design import scene_file
    fr = 1 / cx.fps
    W, H = cx.W, cx.H
    col = p.get("color", "#FFFFFF")
    size = p.get("size", 170)
    y = p.get("y", 0.68) * H
    x = p.get("x", 0.5) * W
    font = p.get("font", "'Bela Bereka', 'Unbounded', sans-serif")
    lead_font = "'Noto Sans Ethiopic', 'Unbounded', sans-serif"
    body, js = [], []
    hero_t, hero_at = p["hero"]
    ha = hero_at * fr
    if p.get("lead"):
        t, a = p["lead"]
        body.append(f'<div id="{cid}-l" class="ln" style="top:{y - size * 0.92:.0f}px;font-size:{size * 0.26:.0f}px">{esc(t)}</div>')
        js.append(f'tl.fromTo("#{cid}-l", {{ opacity: 0, y: 14, filter: "blur(6px)" }}, {{ opacity: 0.92, y: 0, filter: "blur(0px)", duration: {5 * fr:.3f}, ease: "expo.out" }}, {a * fr:.3f});')
    hero = (f'<div id="{cid}-h" class="hw" style="top:{y - size * 0.5:.0f}px;font-size:{size}px">'
            f'<span id="{cid}-r" class="gh" style="color:#FF2A2A">{esc(hero_t)}</span>'
            f'<span id="{cid}-c" class="gh" style="color:#2AF0FF">{esc(hero_t)}</span>'
            f'<span id="{cid}-m" class="mn" style="color:{col}">{esc(hero_t)}</span>'
            f'<span id="{cid}-f" class="gh" style="color:#FFFFFF">{esc(hero_t)}</span></div>')
    body.append(hero)
    js.append(f'tl.set("#{cid}-h", {{ opacity: 0 }}, 0);')
    js.append(f'tl.set("#{cid}-h", {{ opacity: 1 }}, {ha:.3f});')
    js.append(f'tl.fromTo("#{cid}-m", {{ scale: 1.22, filter: "blur(10px)" }}, {{ scale: 1, filter: "blur(0px)", duration: {4 * fr:.3f}, ease: "expo.out" }}, {ha:.3f});')
    jit = [(-18, 6), (14, -4), (-9, 3), (6, -2), (-3, 1), (0, 0)]
    for k, (dx, dy) in enumerate(jit):
        t = ha + k * fr
        js.append(f'tl.set("#{cid}-r", {{ x: {dx}, y: {dy}, opacity: {0.85 if dx else 0} }}, {t:.3f});')
        js.append(f'tl.set("#{cid}-c", {{ x: {-dx}, y: {-dy}, opacity: {0.85 if dx else 0} }}, {t:.3f});')
        js.append(f'tl.set("#{cid}-h", {{ clipPath: "{"inset(0 0 0 0)" if k % 2 == 0 else f"inset({8 + 9 * k}% 0 {50 - 8 * k}% 0)"}" }}, {t:.3f});')
    js.append(f'tl.set("#{cid}-h", {{ clipPath: "inset(-20% -20% -20% -20%)" }}, {ha + 6 * fr:.3f});')
    js.append(f'tl.fromTo("#{cid}-f", {{ opacity: 0.9 }}, {{ opacity: 0, duration: {5 * fr:.3f}, ease: "power2.out" }}, {ha:.3f});')
    js.append(f'tl.fromTo("#{cid}-h", {{ x: 0 }}, {{ x: {-14 if hero_at % 2 else 14}, duration: {max(0.2, dur - ha):.3f}, ease: "none" }}, {ha:.3f});')
    if p.get("tail"):
        t, a = p["tail"]
        body.append(f'<div id="{cid}-t" class="ln" style="top:{y + size * 0.5:.0f}px;font-size:{size * 0.24:.0f}px">{esc(t)}</div>')
        js.append(f'tl.fromTo("#{cid}-t", {{ opacity: 0, y: -10 }}, {{ opacity: 0.85, y: 0, duration: {5 * fr:.3f}, ease: "expo.out" }}, {a * fr:.3f});')
    end = max(0.0, dur - 4 * fr)
    js.append(f'tl.set("#{cid}-r", {{ x: 22, opacity: 0.8 }}, {end:.3f});')
    js.append(f'tl.set("#{cid}-c", {{ x: -22, opacity: 0.8 }}, {end:.3f});')
    js.append(f'tl.to("#{cid}-all", {{ x: 60, opacity: 0, clipPath: "inset(40% 0 35% 0)", duration: {4 * fr:.3f}, ease: "power3.in" }}, {end:.3f});')
    css = (f"#{cid}-all {{ position: absolute; inset: 0; }}\n"
           f"#{cid}-all .hw, #{cid}-all .ln {{ position: absolute; left: {x - W / 2:.0f}px; width: {W}px; text-align: center; white-space: nowrap; }}\n"
           f"#{cid}-all .hw {{ font-family: {font}; font-weight: 900; line-height: 1; letter-spacing: -0.01em; }}\n"
           f"#{cid}-all .hw .gh {{ position: absolute; left: 0; width: 100%; top: 0; }}\n"
           f"#{cid}-all .mn {{ display: block; text-shadow: 0 0 40px {col}55, 0 18px 40px rgba(0,0,0,0.7); }}\n"
           f"#{cid}-all .gh {{ opacity: 0; mix-blend-mode: screen; }}\n"
           f"#{cid}-all .ln {{ font-family: {lead_font}; font-weight: 600; color: #E9EEF0; letter-spacing: 0.02em; text-shadow: 0 4px 16px rgba(0,0,0,0.8); }}")
    return scene_file(cx, cid, cx.H, css, f'<div id="{cid}-all">{"".join(body)}</div>', "\n".join(js), transparent=True)


def ov_tint(cx, cid: str, dur: float, p: dict) -> str:
    from .hf_design import scene_file
    fr = 1 / cx.fps
    col = p.get("color", "#FF1A1A")
    a = p.get("alpha", 0.22)
    body = (f'<div id="{cid}-w" style="position:absolute;inset:0;background:{col};mix-blend-mode:multiply;opacity:0"></div>'
            f'<div id="{cid}-v" style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 58% at 50% 42%, transparent 50%, {col} 120%);opacity:0"></div>'
            f'<div id="{cid}-s" style="position:absolute;inset:0;background:repeating-linear-gradient(0deg, rgba(0,0,0,0.16) 0 2px, transparent 2px 5px);opacity:0"></div>')
    js = [f'tl.to("#{cid}-w", {{ opacity: {a}, duration: {6 * fr:.3f}, ease: "power2.out" }}, 0);',
          f'tl.to("#{cid}-s", {{ opacity: 0.6, duration: {6 * fr:.3f} }}, 0);',
          f'tl.to("#{cid}-v", {{ opacity: 0.9, duration: {6 * fr:.3f} }}, 0);']
    pulse = p.get("pulse", 0)
    if pulse:
        t = 6 * fr
        while t + pulse < dur - 6 * fr:
            js.append(f'tl.fromTo("#{cid}-v", {{ opacity: 1 }}, {{ opacity: 0.55, duration: {pulse:.3f}, ease: "sine.inOut", immediateRender: false }}, {t:.3f});')
            t += pulse
    js.append(f'tl.to("#{cid}-all > div", {{ opacity: 0, duration: {6 * fr:.3f}, ease: "power2.in" }}, {max(0, dur - 6 * fr):.3f});')
    return scene_file(cx, cid, cx.H, "", f'<div id="{cid}-all" style="position:absolute;inset:0">{body}</div>', "\n".join(js), transparent=True)


OVERLAYS = {"GlitchCap": ov_glitchcap, "Tint": ov_tint}
