"""Local image assets plus accessible dark/light cybersecurity palette."""
from pathlib import Path
import base64
from html import escape
from ui_text import REGION

ROOT=Path(__file__).resolve().parent
def hero_html(language,native,tool,theme):
    img=ROOT/"assets"/(REGION[language]+".jpg")
    uri="data:image/jpeg;base64,"+base64.b64encode(img.read_bytes()).decode("ascii")
    return f'<section class="kv-hero" style="--photo:url({uri})"><div class="kv-hero-content"><span class="kv-brand">◈ KAVACH</span><h1>{escape(tool)}</h1><span class="kv-language">{escape(native)}</span></div></section>'

def styles(theme):
    dark=theme=="dark"
    colors=("#07121f","#102235","#142b3e","#eaf4f9","#9db4c5","#2ed7b5","#263e51","#091421","#1a3141") if dark else ("#f0f6f8","#ffffff","#e8f4f5","#112e3d","#48616e","#007f72","#b7d0d5","#e3eef1","#f7fbfb")
    bg,panel,field,fg,muted,accent,border,hero,button=colors
    grad="rgba(7,18,31,.97),rgba(7,18,31,.80) 55%,rgba(6,20,31,.28)" if dark else "rgba(240,246,248,.98),rgba(240,246,248,.89) 55%,rgba(240,246,248,.35)"
    return f"""<style>
    :root {{--kv-bg:{bg};--kv-panel:{panel};--kv-field:{field};--kv-fg:{fg};--kv-muted:{muted};--kv-accent:{accent};--kv-border:{border};}}
    [data-testid="stAppViewContainer"], .stApp {{background:{bg};color:{fg};}}
    [data-testid="stHeader"] {{background:{bg};color:{fg};}}
    [data-testid="stToolbar"] {{visibility:hidden;}}
    .block-container {{max-width:1120px;padding-top:2rem;padding-bottom:3rem;}}
    h1,h2,h3,h4,h5,h6,p, label, [data-testid="stMarkdownContainer"] {{color:{fg};}}
    [data-testid="stCaptionContainer"] p,.stCaption p {{color:{muted};}}
    .kv-hero {{ position:relative;overflow:hidden;border:1px solid {border};border-radius:22px; min-height:205px; margin:.5rem 0 1.15rem; background:{hero}; isolation:isolate; }}
    .kv-hero::before {{content:"";position:absolute;inset:0;z-index:-1;background-image:linear-gradient(90deg,{grad}),var(--photo);background-position:center,right 48%;background-size:cover,48% auto;background-repeat:no-repeat;}}
    .kv-hero::after {{content:"";position:absolute;inset:0;z-index:-1;opacity:.12;background-image:linear-gradient({border} 1px,transparent 1px),linear-gradient(90deg,{border} 1px,transparent 1px);background-size:28px 28px;mask-image:linear-gradient(90deg,#000,transparent);}}
    .kv-hero-content {{padding:2.2rem 2.4rem;max-width:75%;}}
    .kv-brand {{color:{accent};font-weight:800;letter-spacing:.15em;font-size:.9rem;}}
    .kv-hero h1 {{margin:.5rem 0 .45rem;padding:0;line-height:1.25;font-size:clamp(1.65rem,3.5vw,2.5rem);font-weight:780;}}
    .kv-language {{color:{muted};font-size:1rem;}}
    div[data-testid="stVerticalBlockBorderWrapper"],div[data-testid="stExpander"] {{border-color:{border};border-radius:16px;background:{panel};}}
    div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input {{background:{field}!important;color:{fg}!important;caret-color:{accent};border-radius:12px;}}
    [data-baseweb="select"] > div,[data-baseweb="textarea"],[data-baseweb="input"] {{background:{field}!important;color:{fg}!important;border-color:{border}!important;}}
    [data-baseweb="select"] span,[data-baseweb="select"] div,[data-baseweb="select"] svg {{color:{fg}!important;}}
    [data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"] {{background:{panel}!important;color:{fg}!important;}}
    [role="option"]:hover {{background:{field}!important;}}
    .stButton > button {{border-radius:11px;border:1px solid {border};background:{button};color:{fg};min-height:44px;font-weight:600;}}
    .stButton > button:hover {{border-color:{accent};color:{accent};}}
    .stButton > button[kind="primary"],.stButton > button[data-testid="stBaseButton-primary"] {{background:{accent}!important;color:#061b1e!important;border:1px solid {accent};font-weight:750;}}
    .stButton > button[kind="primary"] p,.stButton > button[data-testid="stBaseButton-primary"] p {{color:#061b1e!important;}}
    .stButton > button:disabled {{opacity:.55;}}
    [data-testid="stAlert"] {{border-radius:12px;}}
    [data-testid="stAlert"] p {{color:{fg};}}
    [data-testid="stWidgetLabel"] p, [data-testid="stCheckbox"] p,[data-testid="stRadio"] p, summary {{color:{fg};}}
    [data-testid="stExpander"] svg {{color:{fg};}}
    .kv-foot {{margin-top:1.5rem;border-top:1px solid {border};padding-top:.9rem;color:{muted};font-size:.8rem;}}
    @media(max-width:700px) {{.kv-hero-content{{max-width:95%;padding:1.3rem}}.kv-hero{{min-height:155px}}.kv-hero::before{{background-size:cover,cover}}}}
    </style>"""
