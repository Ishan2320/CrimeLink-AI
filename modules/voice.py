import streamlit as st
from streamlit_mic_recorder import speech_to_text

def voice_search():
    text = speech_to_text(
        language="en",
        use_container_width=True,
        just_once=True,
        key="voice"
    )

    return text