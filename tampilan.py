"""Komponen visual lokal Meteorite Atlas."""

import base64
import re
from html import escape
from random import Random
import streamlit as st

WARNA = ["#24599B", "#9D386A", "#574399", "#22657B"]
IKON = {
    "data": "M4 6a8 3 0 1 0 16 0a8 3 0 1 0 -16 0M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0",
    "ok": "M21 12a9 9 0 1 1-9-9M8 11l4 4 9-11",
    "group": "M9 12H3v-6h6zM21 9h-6V3h6zM18 21h-6v-6h6zM9 9l6-3M6 12l6 6M18 9l-3 6",
    "line": "M3 3v17h18M6 15l5-6 4 3 6-8M16 4h5v5",
    "place": "M20 10q0 5-8 12Q4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0a3 3 0 1 1 6 0",
}


def visual(markup):
    def gambar(match):
        svg = match.group()
        if "xmlns=" not in svg:
            svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
        encoded = base64.b64encode(svg.encode()).decode()
        return f'<img alt="" src="data:image/svg+xml;base64,{encoded}">'

    st.html(re.sub(r"<svg .*?</svg>", gambar, markup, flags=re.S))


def ikon(nama, color):
    return f'<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="{IKON[nama]}"/></svg>'


def tema():
    st.html("""<style>
    .stMainBlockContainer{padding-top:4.6rem;padding-bottom:2rem;max-width:1540px;padding-inline:clamp(1rem,3.2vw,4rem)}
    .stApp [data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:18px}
    .stApp [data-testid="stSidebar"] [role=radiogroup] {gap:4px}
    .stApp [data-testid="stSidebar"] [role=radiogroup] label {padding:8px 12px;border-radius:10px;margin:0;width:100%}
    .stApp [data-testid="stSidebar"] [role=radiogroup] label:has(input:checked){background:linear-gradient(110deg,#dceeff,#ffe0ef);color:#263f7d;font-weight:650}
    .stApp [data-testid="stSidebar"] [role=radiogroup] label:hover{background:#fff0f7}
    .atlas-banner{position:relative;isolation:isolate;border-radius:21px;overflow:hidden;background:linear-gradient(110deg,#d6ebff 0%,#e6e5ff 48%,#ffd6e9 90%);padding:25px 30px;color:white}
    .atlas-banner img{position:absolute;right:0;width: min(66%, 590px);height:100%;object-fit:cover;object-position:right center;max-width:none;top:0;z-index:-1}
    .atlas-logo img{width:40px;height:40px}.atlas-card img{width:22px;height:22px}
    .atlas-banner h1{margin:0!important;padding:7px 0 6px;color:#20345d;letter-spacing:-.04em;line-height:1.13;font-size:clamp(1.7rem,3.1vw,2.9rem)}
    .atlas-banner small{font-size:11px;font-weight:750;letter-spacing:1.8px;color:#8b366a}
    .atlas-banner .intro{max-width:61%;color:#34496d;line-height:1.5;font-size:15px}
    .atlas-grid{display:grid;grid-template-columns:repeat(var(--count),minmax(0,1fr));gap:14px}
    .atlas-card{background:white;border:1px solid #e1e5f2;border-radius:16px;padding:16px 18px;box-shadow:0 4px 14px #25205105}
    .atlas-card header{display:flex;align-items:center;gap:9px;font-size:14px;color:#495570;font-weight:600}
    .atlas-card i{display:grid;place-items:center;width:34px;height:34px;border-radius:11px;background:var(--tint);color:var(--ink);flex-shrink:0}
    .atlas-card strong{display:block;font-size:clamp(25px,2.3vw,36px);line-height:1.2;margin:9px 0 3px;letter-spacing:-.035em;color:#17213d}
    .atlas-card small{color:var(--ink);font-size:13px}
    .atlas-logo{display:flex;align-items:center;gap:10px;font-size:21px;font-weight:750;letter-spacing:-.8px}
    .stApp h3{letter-spacing:-.025em;font-size:1.25rem}
    @media(max-width:1100px){.atlas-banner img{opacity:.6;right:-45px}.atlas-grid{gap:9px}.atlas-card{padding:12px}.atlas-card header{font-size:13px}}
    @media(max-width:940px){.atlas-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.atlas-banner img{opacity:.91}.atlas-banner .intro{max-width:60%}.atlas-banner{padding:20px}}
    @media(max-width:540px){.atlas-banner img{opacity:.2}.atlas-banner .intro{max-width:100%}}
    @media(max-width:420px){.atlas-card i{display:none}.atlas-card header{font-size:12px}.atlas-card small{font-size:12px}}
    .atlas-card:nth-child(1){background:linear-gradient(115deg,#e0f0ff,#f2f9ff);border-color:#cce3fb}
    .atlas-card:nth-child(2){background:linear-gradient(115deg,#ffe1ee,#fff5fa);border-color:#f7cfe3}
    .atlas-card:nth-child(3){background:linear-gradient(115deg,#eee7ff,#f8f5ff);border-color:#e2dafa}
    .atlas-card:nth-child(4){background:linear-gradient(115deg,#dcf2ff,#f0faff);border-color:#cde8f7}
    .atlas-card i{background:#ffffffbf}
    .stApp [data-testid="stSidebar"] [role=radiogroup] label{min-width:100%}
    .stApp [data-testid="stSidebar"] hr{margin:.4rem 0}
    .stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:1rem}
    .stApp [data-testid="stSidebar"]{background:linear-gradient(175deg,#f1f8ff,white 50%,#fff2f8)}
    .stApp .st-key-audit,.stApp .st-key-sorotan,.stApp .st-key-distribusi,.stApp .st-key-peta,.stApp .st-key-inertia,.stApp .st-key-silhouette,.stApp .st-key-status,.stApp .st-key-jumlah{background:#fff;border-radius:17px}
    .stApp .st-key-sorotan{background:linear-gradient(150deg,#fff,#fff5fa)}
    .stApp .st-key-unduhan button{background:#e7f2ff;border:1px solid #c8dffb;color:#234877}
    .stApp .st-key-unduhan .stColumn:nth-child(even) button{background:#ffedf5;border-color:#f8d1e4;color:#863861}
    .stApp .st-key-unduhan button:hover{border-color:#7368ae}
    .atlas-step{display:flex;gap:12px;align-items:center;margin-top:10px;font-size:19px;line-height:1.3;color:#20345d;font-weight:700}
    .atlas-step span{background:#dceeff;color:#24599b;border-radius:10px;padding:7px 10px;font-size:14px}
    .atlas-step.pink span{background:#ffdfed;color:#92315c}
    @media(min-width:541px){.atlas-grid.n3{grid-template-columns:repeat(3,minmax(0,1fr))}}
    @media(max-width:540px){.atlas-grid.n3 .atlas-card:last-child{grid-column:1/-1}.atlas-banner img{opacity:.18}}
    @media(max-width:760px){.stApp .stMainBlockContainer [data-testid="stHorizontalBlock"]:has(.st-key-distribusi) {flex-direction:column}
    .stApp .stMainBlockContainer [data-testid="stHorizontalBlock"]:has(.st-key-distribusi)>[data-testid="stColumn"]{width:100%;flex:1 1 auto}}
    </style>""")


def merek():
    with st.sidebar:
        visual(
            """<div class="atlas-logo"><svg aria-hidden="true" width="40" height="40" viewBox="0 0 40 40"><rect width="40" height="40" rx="13" fill="#467bc2"/><circle cx="20" cy="20" r="9" fill="#fff"/><ellipse cx="20" cy="20" rx="17" ry="5" fill="none" transform="rotate(-35 20 20)" stroke="#ffabd3" stroke-width="2"/><circle cx="10" cy="9" r="1.6" fill="white"/></svg>Meteorite Atlas</div>"""
        )


def banner(judul, kategori, teks):
    rng = Random(42)
    stars = "".join(
        f'<circle cx="{rng.randint(20, 590)}" cy="{rng.randint(2, 210)}" r="{rng.choice([0.6, 1, 1.5])}" opacity="{rng.uniform(0.25, 0.95):.2f}"/>'
        for _ in range(90)
    )
    visual(f"""<div class="atlas-banner">
    <svg aria-hidden="true" viewBox="0 0 600 210" xmlns="http://www.w3.org/2000/svg">
    <defs>
    <radialGradient id="world" cx="32%" cy="4%" r="60%"><stop stop-color="#9ff9fc"/><stop offset=".16" stop-color="#75bffa"/><stop offset=".42" stop-color="#7396e6"/><stop offset=".76" stop-color="#6967bb"/><stop offset="1" stop-color="#38417d"/></radialGradient>
    <linearGradient id="fire" x2="1" y2="0"><stop stop-color="#fffbc9"/><stop offset=".14" stop-color="#ff75ac"/><stop offset=".6" stop-color="#d63d88"/><stop offset="1" stop-color="#f785fd" stop-opacity="0"/></linearGradient>
    <clipPath id="globe"><circle cx="456" cy="239" r="157"/></clipPath></defs>
    <g fill="white">{stars}</g>
    <g fill="none" stroke="#8599cf" opacity=".5" transform="rotate(-19 455 235)"><ellipse cx="455" cy="235" rx="274" ry="107"/><ellipse cx="455" cy="235" rx="303" ry="126"/></g>
    <circle cx="456" cy="239" r="166" fill="#6dfdfb" opacity=".12"/>
    <circle cx="456" cy="239" r="157" fill="url(#world)" stroke="#adffff" stroke-width="2"/>
    <g clip-path="url(#globe)" fill="none" stroke="#b9efff" opacity=".38" transform="rotate(-19 456 239)">
    {"".join(f'<ellipse cx="456" cy="239" rx="{x}" ry="157"/>' for x in [38, 82, 119, 144])}
    {"".join(f'<ellipse cx="456" cy="{y}" rx="174" ry="54"/>' for y in [48, 73, 101, 134, 173, 216])}</g>
    <g transform="translate(258 133) rotate(-31)"><path d="M0 -7 L250 0 L0 7Z" fill="url(#fire)"/><circle r="16" fill="#ffd5b4" opacity=".14"/><circle r="7" fill="#fffad2"/><path d="M-15 16L134 12M45 -16L195 -12" stroke="#fbc5e4" opacity=".65"/></g>
    <g fill="#fff"><circle cx="538" cy="74" r="4"/><path d="M192 43l2 8 8 2-8 2-2 8-2-8-8-2 8-2zM512 15l2 7 7 2-7 2-2 7-2-7-7-2 7-2z"/></g></svg>
    <small>{escape(kategori)}</small><h1>{escape(judul)}</h1><div class="intro">{escape(teks)}</div></div>""")


def metrik(*items):
    cards = []
    for i, (icon, label, value, note) in enumerate(items):
        color = WARNA[i]
        cards.append(
            f'<div class="atlas-card" style="--ink:{color};--tint:{color}12"><header><i>{ikon(icon, color)}</i>{escape(label)}</header><strong>{escape(str(value))}</strong><small>{escape(note)}</small></div>'
        )
    visual(
        f'<div class="atlas-grid n{len(cards)}" style="--count:{len(cards)}">{"".join(cards)}</div>'
    )


def tahap(nomor, judul):
    tone = "pink" if nomor % 2 == 0 else "blue"
    st.html(
        f'<div role="heading" aria-level="3" class="atlas-step {tone}"><span>{nomor:02d}</span>{escape(judul)}</div>'
    )
