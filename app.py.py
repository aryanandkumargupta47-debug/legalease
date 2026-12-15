import streamlit as st
import core

st.set_page_config(page_title="LegalEase Bengaluru", page_icon="⚖️", layout="centered")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Kannada:wght@400;700&display=swap');
h1,h2,h3,p,label,li,button{font-family:'Noto Sans Kannada',sans-serif}
.flag{height:10px;background:linear-gradient(#ffcd00 50%,#c8102e 50%);border-radius:2px}
.stChatMessage{border-radius:14px;padding:.8rem 1rem;margin-bottom:.4rem}
.stButton>button,.stLinkButton>a{border-radius:10px}
</style><div class="flag"></div>""", unsafe_allow_html=True)

lang = "kn" if st.sidebar.radio("Language / ಭಾಷೆ", ["English", "ಕನ್ನಡ"]) == "ಕನ್ನಡ" else "en"
def t(en, kn): return kn if lang == "kn" else en

st.title("LegalEase")
st.write(t("Find the permits your Bengaluru business needs.", "ನಿಮ್ಮ ಬೆಂಗಳೂರಿನ ವ್ಯಾಪಾರಕ್ಕೆ ಬೇಕಾದ ಪರವಾನಗಿಗಳನ್ನು ತಿಳಿಯಿರಿ."))
st.sidebar.info(t("Guidance only, not legal advice. Nothing you type is saved by this app. With AI on, chat messages go to Google Gemini, so do not enter Aadhaar, PAN or other private details.",
                  "ಇದು ಮಾಹಿತಿ ಮಾತ್ರ, ಕಾನೂನು ಸಲಹೆಯಲ್ಲ. ಈ ಆ್ಯಪ್ ಏನನ್ನೂ ಉಳಿಸುವುದಿಲ್ಲ. AI ಬಳಸುವಾಗ ಸಂದೇಶಗಳು Google Gemini ಗೆ ಹೋಗುತ್ತವೆ; ಆಧಾರ್, ಪ್ಯಾನ್ ನಮೂದಿಸಬೇಡಿ."))
st.sidebar.caption(t("Information checked: ", "ಮಾಹಿತಿ ಪರಿಶೀಲನೆ: ") + core.VERIFIED)

tab2, tab1, tab3 = st.tabs([t("Ask the assistant", "ಸಹಾಯಕನನ್ನು ಕೇಳಿ"), t("Check eligibility", "ಅರ್ಹತೆ ಪರಿಶೀಲನೆ"), t("Legal help", "ಕಾನೂನು ನೆರವು")])

with tab1:
    with st.form("f"):
        kind = st.selectbox(t("Business type", "ವ್ಯಾಪಾರದ ಬಗೆ"), list(core.TYPES), format_func=lambda k: core.TYPES[k][lang])
        age = st.number_input(t("Your age", "ನಿಮ್ಮ ವಯಸ್ಸು"), 1, 100, 21)
        turnover = st.number_input(t("Expected yearly turnover (₹ lakh)", "ನಿರೀಕ್ಷಿತ ವಾರ್ಷಿಕ ವಹಿವಾಟು (₹ ಲಕ್ಷ)"), 0.0, 100000.0, 10.0)
        workers = st.number_input(t("Number of employees", "ನೌಕರರ ಸಂಖ್ಯೆ"), 0, 10000, 2)
        osh = st.checkbox(t("Already registered under the OSH Code", "OSH ಸಂಹಿತೆಯಡಿ ಈಗಾಗಲೇ ನೋಂದಾಯಿಸಲಾಗಿದೆ"))
        proof = st.checkbox(t("I have a rent agreement or property proof", "ನನ್ನ ಬಳಿ ಬಾಡಿಗೆ ಕರಾರು ಅಥವಾ ಆಸ್ತಿ ಪುರಾವೆ ಇದೆ"))
        go = st.form_submit_button(t("Show my permits", "ನನ್ನ ಪರವಾನಗಿ ತೋರಿಸಿ"), type="primary")
    if go:
        status, result = core.assess(kind, age, turnover, workers, proof, osh)
        if status == "ineligible":
            st.error(t("You must be 18 or older to apply in your own name.", "ನಿಮ್ಮ ಹೆಸರಿನಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಲು 18 ವರ್ಷ ತುಂಬಿರಬೇಕು."))
        elif status == "more_info":
            st.warning(t("Arrange premises proof before applying.", "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮೊದಲು ಸ್ಥಳದ ಪುರಾವೆ ಸಿದ್ಧಪಡಿಸಿ."))
        else:
            st.success(t("You appear eligible to apply. The authority makes the final decision.", "ನೀವು ಅರ್ಜಿ ಸಲ್ಲಿಸಲು ಅರ್ಹರಂತೆ ಕಾಣುತ್ತೀರಿ. ಅಂತಿಮ ನಿರ್ಧಾರ ಪ್ರಾಧಿಕಾರದ್ದು."))
        label = {"needed": t("Needed", "ಅಗತ್ಯ"), "check": t("Check if it applies", "ಅನ್ವಯವೇ ಪರಿಶೀಲಿಸಿ"), "no": t("Not needed on these answers", "ಈ ಉತ್ತರಗಳ ಪ್ರಕಾರ ಬೇಡ")}
        report = []
        for k, v in result.items():
            p = core.PERMITS[k]
            with st.expander(f"{p['name'][lang]}: {label[v]}", expanded=v == "needed"):
                st.write(p["steps"][lang])
                st.write("**" + t("Documents", "ದಾಖಲೆಗಳು") + ":** " + p["docs"][lang])
                st.link_button(t("Open official portal", "ಅಧಿಕೃತ ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ"), p["url"])
            report.append(f"{p['name'][lang]}: {label[v]}\n{p['docs'][lang]}\n{p['url']}\n")
        if report:
            st.download_button(t("Download checklist", "ಪರಿಶೀಲನಾ ಪಟ್ಟಿ ಡೌನ್‌ಲೋಡ್"), "\n".join(report), "checklist.txt")

with tab2:
    try:
        key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        key = None
    msgs = st.session_state.setdefault("msgs", [])
    if st.sidebar.button(t("Clear chat", "ಚಾಟ್ ಅಳಿಸಿ")):
        msgs.clear()
        st.rerun()
    if not msgs:
        st.info(t("Hi! Ask me anything about permits, licences, online services or legal help in Bengaluru, in English or ಕನ್ನಡ.",
                  "ನಮಸ್ಕಾರ! ಬೆಂಗಳೂರಿನ ಪರವಾನಗಿ, ಆನ್‌ಲೈನ್ ಸೇವೆ ಅಥವಾ ಕಾನೂನು ನೆರವಿನ ಬಗ್ಗೆ ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಏನು ಬೇಕಾದರೂ ಕೇಳಿ."))
        ex = [t("How do I start a bakery in Bengaluru?", "ಬೆಂಗಳೂರಿನಲ್ಲಿ ಬೇಕರಿ ಆರಂಭಿಸುವುದು ಹೇಗೆ?"),
              t("My trade licence application was rejected", "ನನ್ನ ವ್ಯಾಪಾರ ಪರವಾನಗಿ ಅರ್ಜಿ ತಿರಸ್ಕೃತವಾಗಿದೆ"),
              t("I need a lawyer, who can I contact?", "ನನಗೆ ವಕೀಲರು ಬೇಕು, ಯಾರನ್ನು ಸಂಪರ್ಕಿಸಲಿ?"),
              t("How to register GST online?", "ಜಿಎಸ್‌ಟಿ ಆನ್‌ಲೈನ್ ನೋಂದಣಿ ಹೇಗೆ?")]
        cols = st.columns(2)
        for i, x in enumerate(ex):
            if cols[i % 2].button(x, key=f"ex{i}", use_container_width=True):
                st.session_state["pending"] = x
                st.rerun()
    for m in msgs:
        st.chat_message(m["role"]).markdown(m["content"])
    q = st.chat_input(t("Type your question here", "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಇಲ್ಲಿ ಬರೆಯಿರಿ"), max_chars=600) or st.session_state.pop("pending", None)
    if q:
        if sum(m["role"] == "user" for m in msgs) >= 30:
            st.warning(t("Chat limit reached. Use Clear chat in the sidebar.", "ಚಾಟ್ ಮಿತಿ ತಲುಪಿದೆ. ಸೈಡ್‌ಬಾರ್‌ನಲ್ಲಿ ಚಾಟ್ ಅಳಿಸಿ."))
        else:
            msgs.append({"role": "user", "content": q})
            st.chat_message("user").markdown(q)
            with st.chat_message("assistant"), st.spinner(t("Thinking...", "ಯೋಚಿಸುತ್ತಿದೆ...")):
                msgs.append({"role": "assistant", "content": core.answer(msgs, lang, key)})
            st.rerun()

with tab3:
    st.write(t("For disputes, notices or rejected applications, contact official legal aid. Free services depend on eligibility.",
               "ವಿವಾದ, ನೋಟಿಸ್ ಅಥವಾ ತಿರಸ್ಕೃತ ಅರ್ಜಿಗಳಿಗೆ ಅಧಿಕೃತ ಕಾನೂನು ನೆರವು ಸಂಪರ್ಕಿಸಿ. ಉಚಿತ ಸೇವೆ ಅರ್ಹತೆಯ ಮೇಲೆ ಅವಲಂಬಿತ."))
    for name, phone, url in core.LAWYERS:
        with st.container(border=True):
            st.subheader(phone)
            st.write(name)
            st.link_button(t("Website", "ಜಾಲತಾಣ"), url)
