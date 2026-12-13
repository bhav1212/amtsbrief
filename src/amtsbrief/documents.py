import io
import os
import re
import shutil
import subprocess
from threading import RLock

import pypdfium2 as pdfium
from PIL import Image, ImageOps, UnidentifiedImageError
from reportlab.pdfgen.canvas import Canvas

LOCK = RLock()
SAMPLE = (
    "Absender: Musterstelle Beispielstadt",
    "Datum: 04.03.2030",
    "Betreff: Fehlender Nachweis",
    "Sehr geehrte Damen und Herren,",
    "bitte reichen Sie den fehlenden Nachweis bis zum 18.03.2030 ein.",
    "Der vorgemerkte Betrag lautet 42,50 EUR.",
    "Mit freundlichen Gruessen",
    "Musterstelle (erfundener Beispielbrief)",
)


class DocumentError(ValueError):
    pass


def example_pdf():
    buf = io.BytesIO()
    pdf = Canvas(buf)
    for i, line in enumerate(SAMPLE):
        pdf.drawString(55, 755 - i * 27, line)
    pdf.save()
    return buf.getvalue()


def ocr(image):
    lang = os.getenv("OCR_LANG", "deu")
    if not re.fullmatch(r"[a-z]{3}(?:\+[a-z]{3})*", lang) or not shutil.which(
        "tesseract"
    ):
        raise DocumentError(
            "Install Tesseract and the German language pack; see the OCR setup."
        )
    if image.width * image.height > 16_000_000:
        raise DocumentError("Reduce the image to 16 megapixels or less.")
    buf = io.BytesIO()
    ImageOps.grayscale(ImageOps.exif_transpose(image)).save(buf, format="PNG")
    try:
        result = subprocess.run(
            ["tesseract", "stdin", "stdout", "-l", lang, "--psm", "6"],
            input=buf.getvalue(),
            capture_output=True,
            timeout=40,
        )
    except subprocess.TimeoutExpired as exc:
        raise DocumentError(
            "OCR timed out. Crop or downsize the scan and retry."
        ) from exc
    if result.returncode:
        raise DocumentError(
            "OCR failed. Check the installed language pack with tesseract --list-langs."
        )
    return result.stdout.decode("utf-8").strip()


def extract(data: bytes):
    if not data or len(data) > 15_000_000:
        raise DocumentError("Choose a nonempty document smaller than 15 MB.")
    pages = []
    if data.startswith(b"%PDF-"):
        try:
            with LOCK, pdfium.PdfDocument(data) as document:
                if len(document) > 12:
                    raise DocumentError("Split the letter into at most 12 pages.")
                for page in document:
                    try:
                        textpage = page.get_textpage()
                        try:
                            text = textpage.get_text_bounded().strip()
                        finally:
                            textpage.close()
                        if not text:
                            scale = min(3, 2400 / max(1, *page.get_size()))
                            bitmap = page.render(scale=scale)
                            try:
                                text = ocr(bitmap.to_pil())
                            finally:
                                bitmap.close()
                        pages.append(text)
                    finally:
                        page.close()
        except pdfium.PdfiumError as exc:
            raise DocumentError("Unreadable or password-protected PDF.") from exc
    else:
        try:
            with Image.open(io.BytesIO(data)) as img:
                pages.append(ocr(img))
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise DocumentError("Choose a readable PNG, JPEG or PDF.") from exc
    if not any(pages):
        raise DocumentError("No readable text. Try a sharper crop or a text PDF.")
    return "\n".join(pages)
