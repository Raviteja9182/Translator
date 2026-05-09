import html
import json
from io import BytesIO

import streamlit as st
import streamlit.components.v1 as components
from deep_translator import GoogleTranslator
from gtts import gTTS


LANGUAGES = {
    "Telugu": {"translate": "te", "voice": "te"},
    "Hindi": {"translate": "hi", "voice": "hi"},
    "Tamil": {"translate": "ta", "voice": "ta"},
    "Kannada": {"translate": "kn", "voice": "kn"},
    "Malayalam": {"translate": "ml", "voice": "ml"},
    "French": {"translate": "fr", "voice": "fr"},
    "Spanish": {"translate": "es", "voice": "es"},
    "German": {"translate": "de", "voice": "de"},
    "Japanese": {"translate": "ja", "voice": "ja"},
    "Chinese": {"translate": "zh-CN", "voice": "zh-CN"},
}


st.set_page_config(
    page_title="English Language Translator",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp {
            background: #f4f7fb;
        }

        .hero {
            background: linear-gradient(135deg, #172554, #2563eb);
            border-radius: 16px;
            padding: 32px;
            color: white;
            margin-bottom: 28px;
        }

        .hero h1 {
            font-size: 42px;
            margin: 0 0 8px 0;
            letter-spacing: 0;
        }

        .hero p {
            color: #bfdbfe;
            font-size: 18px;
            margin: 0;
        }

        .result-box {
            background: white;
            border: 1px solid #dbe4f0;
            border-radius: 12px;
            min-height: 220px;
            padding: 18px;
            color: #0f172a;
            font-size: 18px;
            line-height: 1.6;
            white-space: pre-wrap;
        }

        div.stButton > button {
            border-radius: 9px;
            padding: 0.65rem 1.25rem;
            font-weight: 700;
        }

        textarea {
            border-radius: 12px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def translate_text(text, target_language):
    language_code = LANGUAGES[target_language]["translate"]
    return GoogleTranslator(source="en", target=language_code).translate(text)


def create_voice_audio(text, target_language):
    voice_code = LANGUAGES[target_language]["voice"]
    audio_file = BytesIO()
    gTTS(text=text, lang=voice_code).write_to_fp(audio_file)
    audio_file.seek(0)
    return audio_file


if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "audio_file" not in st.session_state:
    st.session_state.audio_file = None


st.markdown(
    """
    <div class="hero">
        <h1>English Language Translator</h1>
        <p>Translate English into 10 languages and listen to the translated voice output.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

left_column, right_column = st.columns([1, 1], gap="large")

with left_column:
    st.subheader("English Text")
    english_text = st.text_area(
        "Enter English text",
        height=230,
        label_visibility="collapsed",
        placeholder="Type English text here...",
    )

    target_language = st.selectbox("Target Language", list(LANGUAGES.keys()))

    button_column_1, button_column_2 = st.columns([1, 1])
    translate_clicked = button_column_1.button(
        "Translate",
        type="primary",
        use_container_width=True,
    )
    clear_clicked = button_column_2.button("Clear", use_container_width=True)

with right_column:
    st.subheader("Translated Text")
    output_text = st.session_state.translated_text or "Your translated text will appear here."
    st.markdown(
        f'<div class="result-box">{html.escape(output_text)}</div>',
        unsafe_allow_html=True,
    )

    if st.session_state.translated_text:
        copy_payload = json.dumps(st.session_state.translated_text)
        components.html(
            f"""
            <button
                onclick='navigator.clipboard.writeText({copy_payload})'
                style='
                    width: 100%;
                    border: 0;
                    border-radius: 9px;
                    background: #e2e8f0;
                    color: #0f172a;
                    font-weight: 700;
                    padding: 0.65rem 1.25rem;
                    cursor: pointer;
                    margin-bottom: 10px;
                '
            >
                Copy Translation
            </button>
            """,
            height=58,
        )

        st.download_button(
            "Download Translation",
            data=st.session_state.translated_text,
            file_name="translation.txt",
            mime="text/plain",
            use_container_width=True,
        )

        if st.session_state.audio_file is not None:
            st.audio(st.session_state.audio_file, format="audio/mp3", autoplay=True)


if translate_clicked:
    if not english_text.strip():
        st.error("Please enter English text first.")
    else:
        try:
            with st.spinner("Translating and preparing voice output..."):
                translated = translate_text(english_text.strip(), target_language)
                audio_file = create_voice_audio(translated, target_language)

            st.session_state.translated_text = translated
            st.session_state.audio_file = audio_file
            st.rerun()
        except Exception as error:
            st.error(
                "Could not translate or create voice output. Please check the "
                f"internet connection and try again. Details: {error}"
            )

if clear_clicked:
    st.session_state.translated_text = ""
    st.session_state.audio_file = None
    st.rerun()
