import streamlit as st
from dotenv import load_dotenv

from amtsbrief.documents import DocumentError, example_pdf, extract
from amtsbrief.reader import calendar, explain_with_model, read

load_dotenv()
st.set_page_config(page_title="Amtsbrief Klartext")
st.title("Amtsbrief Klartext")
st.write(
    "Read the request, check the date, and prepare a reply. Your letter stays on this device by default."
)
st.caption(
    "Orientation only, not legal advice. Verify every date and instruction against the original."
)
upload = st.file_uploader(
    "German letter (PDF, PNG or JPEG)", type=["pdf", "png", "jpg", "jpeg"]
)
if st.button("Read letter" if upload else "Run example", type="primary"):
    st.session_state.pop("letter", None)
    try:
        text = extract(upload.getvalue() if upload else example_pdf())
        st.session_state["letter"] = (text, read(text))
    except DocumentError as exc:
        st.error(str(exc))
if "letter" in st.session_state:
    source, letter = st.session_state["letter"]
    st.subheader(letter.subject)
    st.text("Sender: " + letter.sender)
    st.write(letter.explanation)
    st.text(
        "Amounts mentioned (not necessarily due): "
        + (", ".join(letter.amounts) or "Not identified")
    )
    st.subheader("Dates to verify")
    st.write(letter.urgency)
    st.text("\n".join(letter.evidence) or "No explicit supported deadline found.")
    if letter.dates:
        confirmed = st.selectbox(
            "Date to export after checking the original", letter.dates
        )
        st.download_button(
            "Download all-day calendar event",
            calendar(confirmed, letter.subject),
            "deadline.ics",
            "text/calendar",
        )
    st.subheader("Requested action in the letter")
    st.text("\n".join(letter.actions) or "Not identified; read the original.")
    st.subheader("Draft reply in German")
    st.text(letter.draft)
    st.download_button(
        "Download editable reply", letter.draft, "reply.txt", "text/plain"
    )
    with st.expander("Original extracted text"):
        st.text(source)
    with st.expander("Optional model explanation"):
        lang = st.selectbox(
            "Explanation language", ["English", "German", "French", "Spanish", "Hindi"]
        )
        consent = st.checkbox(
            "I consent to sending this letter to my configured hosted provider (not needed for local Ollama)."
        )
        if st.button("Generate explanation"):
            try:
                st.text(explain_with_model(source, lang, consent))
            except DocumentError as exc:
                st.error(str(exc))
