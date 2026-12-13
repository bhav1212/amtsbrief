import io
import os
import shutil
from datetime import date

import pytest
from icalendar import Calendar
from PIL import Image, ImageDraw, ImageFont

from amtsbrief.documents import DocumentError, example_pdf, extract
from amtsbrief.reader import calendar, explain_with_model, read


def test_real_text_pdf_to_review_and_export():
    letter = read(extract(example_pdf()), date(2030, 3, 14))
    assert letter.dates == [date(2030, 3, 18)] and letter.amounts == ["42,50 EUR"]
    assert (
        letter.sender == "Musterstelle Beispielstadt"
        and letter.subject == "Fehlender Nachweis"
    )
    assert (
        letter.actions
        and "provide a document" in letter.explanation
        and "seven days" in letter.urgency
    )
    assert "Mit freundlichen Grüßen" in letter.draft
    event = Calendar.from_ical(calendar(letter.dates[0], letter.subject)).walk(
        "VEVENT"
    )[0]
    assert event.decoded("dtstart") == date(2030, 3, 18) and event.decoded(
        "dtend"
    ) == date(2030, 3, 19)


def test_relative_and_invalid_dates_are_not_calendar_events():
    letter = read(
        "Datum: 11.02.2030\nAntwort innerhalb von zwei Wochen nach Zugang.\nFrist: 31.02.2030"
    )
    assert (
        not letter.dates
        and "invalid date" in letter.evidence[0]
        and "Relative wording" in letter.evidence[1]
    )


def test_multiple_dates_and_amount_not_mistaken_for_payment():
    letter = read(
        "Betreff: Auskunft\nBetrag: 1.234,56 EUR\nbis 03.04.2030 oder bis 12.04.2030"
    )
    assert len(letter.dates) == 2 and letter.amounts == ["1.234,56 EUR"]
    assert "No explicit instruction" in letter.explanation


def test_real_german_image_ocr():
    if not shutil.which("tesseract") and not os.getenv("REQUIRE_GERMAN_OCR"):
        pytest.skip("Install Tesseract for the image integration test")
    image = Image.new("RGB", (1200, 180), "white")
    ImageDraw.Draw(image).text(
        (20, 40),
        "Frist: 18.03.2030",
        font=ImageFont.load_default(size=52),
        fill="black",
    )
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    assert read(extract(buf.getvalue())).dates == [date(2030, 3, 18)]


def test_hosted_model_needs_both_consents(monkeypatch):
    monkeypatch.setenv("LETTER_MODEL", "openai/example")
    monkeypatch.setenv("LETTER_ALLOW_HOSTED", "true")
    with pytest.raises(DocumentError, match="consent"):
        explain_with_model("synthetic", "English", False)
    with pytest.raises(DocumentError):
        extract(b"not an image")
