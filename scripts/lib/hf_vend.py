"""Vending grammar for HyperFrames (2026-12-02, haku edit): product-label captions.

TagCap  one phrase as a product label. Small lead words fade up first; the key word sits on a rounded label sticker
        (cream by default, dark ink) that drops in from above with a tilt and a springy landing, like a box falling
        into a vending tray, then floats; an optional amber LED tag ("01") sits on its corner. It leaves by tipping
        and dropping out of frame.
        p: lead [text, at], hero [text, at], tail [text, at] (at = frames from the overlay start), bg, ink, tag, y (0-1),
        size (px), font (CSS family for the hero), tilt (deg, default alternates by hero frame).
Timings are STARTING DEFAULTS chosen on stills.
"""
from __future__ import annotations

import html


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def ov_tagcap(cx, cid: str, dur: float, p: dict) -> str:
    from .hf_design import scene_file
    fr = 1 / cx.fps
    W, H = cx.W, cx.H
    bg = p.get("bg", "#F1EADB")
    ink = p.get("ink", "#0B1F14")
    size = p.get("size", 140)
    y = p.get("y", 0.68) * H
    font = p.get("font", "'Noto Sans Ethiopic', 'Unbounded', sans-serif")
    lead_font = "'Noto Sans Ethiopic', 'Unbounded', sans-serif"
    hero_t, hero_at = p["hero"]
    size = min(size, 0.84 * W / (len(hero_t) * 0.86 + 0.7))  # longest label still fits the frame
    ls = max(58, size * 0.42)                                 # lead/tail line size, readable on a phone
    ha = hero_at * fr
    tilt = p.get("tilt", -5 if hero_at % 2 else 4)
    body, js = [], []
    if p.get("lead"):
        t, a = p["lead"]
        body.append(f'<div id="{cid}-l" class="ln" style="bottom:{H - (y - size * 0.66 - 24):.0f}px;font-size:{ls:.0f}px">{esc(t)}</div>')
        js.append(f'tl.fromTo("#{cid}-l", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: {6 * fr:.3f}, ease: "power3.out" }}, {a * fr:.3f});')
    tag = f'<span class="tg">{esc(p["tag"])}</span>' if p.get("tag") else ""
    body.append(f'<div id="{cid}-w" class="wrap" style="top:{y - size * 0.62:.0f}px"><div id="{cid}-h" class="lab" style="font-size:{size}px">{tag}{esc(hero_t)}</div></div>')
    js.append(f'tl.set("#{cid}-h", {{ opacity: 0 }}, 0);')
    js.append(f'tl.fromTo("#{cid}-h", {{ opacity: 1, y: -{H * 0.22:.0f}, rotation: {tilt * 3}, scale: 0.9 }}, '
              f'{{ opacity: 1, y: 0, rotation: {tilt}, scale: 1, duration: {14 * fr:.3f}, ease: "back.out(2.2)" }}, {ha:.3f});')
    js.append(f'tl.fromTo("#{cid}-h", {{ boxShadow: "0 60px 60px rgba(0,0,0,0.0)" }}, {{ boxShadow: "0 22px 40px rgba(0,0,0,0.45)", duration: {12 * fr:.3f} }}, {ha:.3f});')
    hold = max(0.2, dur - ha - 18 * fr)
    js.append(f'tl.to("#{cid}-h", {{ rotation: {tilt * 0.4:.2f}, y: -8, duration: {hold:.3f}, ease: "sine.inOut" }}, {ha + 14 * fr:.3f});')
    if p.get("tail"):
        t, a = p["tail"]
        body.append(f'<div id="{cid}-t" class="ln" style="top:{y + size * 0.72 + 26:.0f}px;font-size:{ls:.0f}px">{esc(t)}</div>')
        js.append(f'tl.fromTo("#{cid}-t", {{ opacity: 0, y: -12 }}, {{ opacity: 0.95, y: 0, duration: {6 * fr:.3f}, ease: "power3.out" }}, {a * fr:.3f});')
    end = max(ha + 16 * fr, dur - 5 * fr)
    js.append(f'tl.to("#{cid}-h", {{ y: {H * 0.3:.0f}, rotation: {tilt * -4}, opacity: 0, duration: {5 * fr:.3f}, ease: "power3.in" }}, {end:.3f});')
    js.append(f'tl.to("#{cid}-all .ln", {{ opacity: 0, duration: {4 * fr:.3f} }}, {end:.3f});')
    css = (f"#{cid}-all {{ position: absolute; inset: 0; }}\n"
           f"#{cid}-all .ln {{ position: absolute; left: 0; width: {W}px; padding: 0 80px; text-align: center; line-height: 1.25; font-family: {lead_font}; font-weight: 800; color: #F4EEDF; letter-spacing: 0.02em; text-shadow: 0 3px 14px rgba(0,0,0,0.85), 0 0 4px rgba(0,0,0,0.8); }}\n"
           f"#{cid}-all .wrap {{ position: absolute; left: 0; width: {W}px; display: flex; justify-content: center; }}\n"
           f"#{cid}-all .lab {{ position: relative; background: {bg}; color: {ink}; font-family: {font}; font-weight: 900; line-height: 1; letter-spacing: 0.04em; padding: 0.16em 0.34em 0.12em; border-radius: 0.16em; white-space: nowrap; transform-origin: 50% 0%; }}\n"
           f"#{cid}-all .tg {{ position: absolute; left: -0.4em; top: -1.1em; font: 800 {max(38, size * 0.3):.0f}px 'Unbounded', sans-serif; color: #FFB15A; background: #0B1F14; padding: 0.25em 0.45em; border-radius: 0.4em; letter-spacing: 0.06em; text-shadow: 0 0 10px rgba(255,160,70,0.9); }}")
    return scene_file(cx, cid, cx.H, css, f'<div id="{cid}-all">{"".join(body)}</div>', "\n".join(js), transparent=True)


OVERLAYS = {"TagCap": ov_tagcap}
