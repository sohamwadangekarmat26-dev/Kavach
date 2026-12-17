"""Kavach public-facing dashboard. Only Param 2 performs AI inference."""
import hashlib
import streamlit as st
from engine import normalize_message, DetectorError
from key_store import read_key
from locales import LOCALES
from plain_language import PLAIN
from extra_locales import LEVELS,MODES
from lexical_engine import simplify_message
from intent_screen import intent_index,screen
from ui_text import UI
from theme import styles,hero_html

st.set_page_config(page_title="Kavach | Digital safety",page_icon="🛡️",layout="wide",initial_sidebar_state="collapsed")
st.session_state.setdefault("display_language","English")
st.session_state.setdefault("appearance","dark")
st.session_state.setdefault("tool","screen")
languages=list(LOCALES)

def set_state(name,value):
    st.session_state[name]=value

def label(lang):
    native=LOCALES[lang]["name"]
    return native if native==lang else f"{native} · {lang}"

language=st.session_state["display_language"]
t=LOCALES[language]
plain=PLAIN[language]
ui=UI[language]
appearance=st.session_state["appearance"]
tool=st.session_state["tool"]
st.markdown(styles(appearance),unsafe_allow_html=True)

# Only controls relevant to the user are visible; no API or classifier internals.
top,theme_controls=st.columns([3,2],vertical_alignment="center")
with top:
    st.markdown("**KAVACH** · "+t["name"])
with theme_controls:
    st.caption(ui["appearance"])
    light,dark=st.columns(2)
    light.button("☀ "+ui["light"],type="primary" if appearance=="light" else "secondary",use_container_width=True,
                 on_click=set_state,args=("appearance","light"),key="light")
    dark.button("☾ "+ui["dark"],type="primary" if appearance=="dark" else "secondary",use_container_width=True,
                on_click=set_state,args=("appearance","dark"),key="dark")

with st.expander(ui["language"],expanded=True):
    for start in range(0,len(languages),4):
        for col,lang in zip(st.columns(4),languages[start:start+4]):
            col.button(label(lang),type="primary" if language==lang else "secondary",use_container_width=True,
                       key="lang_"+lang,on_click=set_state,args=("display_language",lang))

a,b=st.columns(2)
a.button("🛡 "+t["title"],type="primary" if tool=="screen" else "secondary",use_container_width=True,
         on_click=set_state,args=("tool","screen"),key="tool_screen")
b.button("📖 "+plain["tool"],type="primary" if tool=="read" else "secondary",use_container_width=True,
         on_click=set_state,args=("tool","read"),key="tool_read")
st.markdown(hero_html(language,t["name"],t["title"] if tool=="screen" else plain["tool"],appearance),unsafe_allow_html=True)

key=read_key()
if not key:
    st.warning(t["unavailable"])
    st.caption("SETUP_API_KEY.bat — one-time setup on Windows. PARAM_API_KEY — hosted deployment.")

if tool=="screen":
    with st.container(border=True):
        st.warning(t["warning"])
        st.caption(t["privacy"])
        message=st.text_area(t["input"],height=175,max_chars=4000,key="message")
        consent=st.checkbox(t["consent"],key="consent")
        digest=hashlib.sha256(message.encode()).hexdigest()
        if st.session_state.get("last_digest")!=digest or not consent:
            st.session_state.pop("last_result",None)
        if st.button(t["analyze"],type="primary",disabled=not(key and consent and message.strip()),use_container_width=True,key="check"):
            st.session_state.pop("last_result",None)
            try:
                with st.spinner(t["busy"]):
                    clean=normalize_message(message)
                    if len(clean)<12 or len(clean)>4000:
                        result={"level":"UNCERTAIN"}
                    else:
                        if "prototype_vectors" not in st.session_state:
                            st.session_state["prototype_vectors"]=intent_index(key,lambda _:None,False)
                        result=screen(message,key,st.session_state["prototype_vectors"],False)
                st.session_state["last_result"]=result
                st.session_state["last_digest"]=digest
            except (DetectorError,OSError):
                st.error(t["unavailable"])
    if "last_result" in st.session_state and consent:
        with st.container(border=True):
            st.subheader(t["result"])
            level=st.session_state["last_result"]["level"]
            labels={"HIGH CONCERN":LEVELS[language][0],"ELEVATED":LEVELS[language][1],
                    "UNCERTAIN":t["uncertain"],"LOWER CONCERN":t["lower"]}
            if level=="HIGH CONCERN":st.error(labels[level])
            elif level in ("ELEVATED","UNCERTAIN"):st.warning(labels[level])
            else:st.info(labels[level])
            st.write(t["warning"])
else:
    with st.container(border=True):
        st.caption(plain["note"])
        mode=st.radio(ui["target"],["same","second"],format_func=lambda m:MODES[language][0 if m=="same" else 1],horizontal=True,key="read_mode")
        source_language=st.selectbox(ui["source"],languages,index=languages.index(language),format_func=label,key="source_language")
        target_language=source_language if mode=="same" else st.selectbox(ui["target"],[x for x in languages if x!=source_language],format_func=label,key="target_"+source_language)
        source=st.text_area(t["input"],height=175,max_chars=1200,key="plain_source")
        # WordNet runs locally when installed. No user-visible optimization toggles.
        # External lookup is kept as an intentional separate, opt-in action.
        online_word=""
        if source_language=="English":
            with st.expander("Online dictionary (optional)"):
                st.caption("Enter one non-sensitive English word from your sample. Only this word is sent to dictionaryapi.dev, not the message or your key.")
                online_word=st.text_input("Dictionary word",max_chars=32,key="online_word")
        st.caption(t["privacy"])
        consent=st.checkbox(t["consent"],key="simple_consent")
        signature=hashlib.sha256(repr((source,source_language,target_language,online_word)).encode()).hexdigest()
        if st.session_state.get("lexical_signature")!=signature or not consent:
            st.session_state.pop("lexical_result",None)
        if st.button(plain["tool"],type="primary",disabled=not(key and consent and source.strip()),use_container_width=True,key="simplify"):
            st.session_state.pop("lexical_result",None)
            try:
                with st.spinner(t["busy"]):
                    result=simplify_message(source,source_language,target_language,key,False,online_word,True)
                st.session_state["lexical_result"]=result
                st.session_state["lexical_signature"]=signature
            except (DetectorError,ValueError,OSError):
                st.error(t["unavailable"])
    if "lexical_result" in st.session_state and consent:
        result=st.session_state["lexical_result"]
        with st.container(border=True):
            st.subheader(PLAIN[target_language]["output"])
            if result["simplified"] is not None:
                st.text_area(PLAIN[target_language]["output"],value=result["simplified"],disabled=True,
                             label_visibility="collapsed",height=125,key="lexical_"+signature)
            else:
                st.caption(PLAIN[target_language]["note"])
                st.caption("Related explanations, not a full translation.")
            for item in result["annotations"]:
                with st.container(border=True):
                    st.markdown("**"+item["term"].replace("*","")+"**")
                    if item.get("definition"):st.write(item["definition"])
                    if item.get("english_reference"):st.write("English reference only: "+item["english_reference"])
                    if item.get("url"):
                        st.caption(str(item["source"])+" · "+str(item.get("license") or "")+" · "+str(item["url"])+" "+str(item.get("license_url") or ""))
            if not any(a.get("definition") or a.get("english_reference") for a in result["annotations"]):
                st.info(PLAIN[target_language]["no_match"])
            if result["simplified"]==result["original"] and result["annotations"]:
                st.caption(PLAIN[target_language]["note"])
            if online_word:
                for note in result["notes"]:
                    if "online" in note.lower() or "dictionary" in note.lower():
                        st.caption(note)
st.markdown('<div class="kv-foot">KAVACH · BharatGen Param 2 Embedding</div>',unsafe_allow_html=True)
