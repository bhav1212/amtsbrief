# Amtsbrief Klartext

![Status: alpha](https://img.shields.io/badge/status-alpha-205782)

Read a German official letter locally, identify the requested action, and review explicit deadlines before exporting them.

![Working letter reader showing a date extracted from an invented PDF](docs/demo.png)

**Orientation only. This is not legal advice.** A missed or misread date can matter. Always check the original and consult a qualified adviser when necessary.

## The problem

A letter may contain an issue date, a payment amount and a response deadline. They mean different things. Amtsbrief shows the wording behind a detected deadline and does not silently convert “within two weeks of receipt” into a calendar date.

## Features

PDF text extraction, local German OCR for photographed or scanned pages, sender and subject detection, amounts mentioned, quoted action requests, relative-deadline warnings and urgency relative to today. Get a plain-English explanation, a cautious editable formal German reply, and an all-day `.ics` for a date you select. Optional model explanations support other languages.

## Quickstart

With Git and [uv](https://docs.astral.sh/uv/):

```sh
git clone https://github.com/bhav1212/amtsbrief.git
cd amtsbrief
uv run --locked streamlit run app.py
```

Open <http://127.0.0.1:8501> and click **Run example**. This creates and reads a synthetic PDF in memory. Confirm that `04.03.2030` is the issue date and only `18.03.2030` is offered for export. Text PDFs need no OCR installation.

## Printable review worksheet

Open [the review worksheet](docs/review-worksheet.html) from your local checkout
in a browser. It starts with blank sender, requested-action and deadline fields;
no extracted or assumed value is filled in. Check the original letter, record
only confirmed information, and use the evidence area for quoted wording and
unresolved questions. Leave uncertain fields blank.

Use your browser's **Print** command to print the blank sheet or your completed
copy. The page works offline and does not save entries. Keep printed and saved
copies private; reloading the file is not a way to save your review.

## Configuration and privacy

**Local by default.** Files are read in memory on a loopback-only server; the app does not persist documents or send them to an API. Close the session when finished. Do not expose this personal workstation tool as a public upload service.

For image or scan OCR, install [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) and its German data. On Ubuntu the packages are `tesseract-ocr` and `tesseract-ocr-deu`. Check `tesseract --list-langs` for `deu`. Set `OCR_LANG` in `.env` only if you have the matching language data. Limit: 12 pages, 15 MB, 16 MP per uploaded image. Check OCR carefully.

No model is required. To request a translation or a generated explanation, start local Ollama, pull `llama3.2`, and launch `uv run --extra model streamlit run app.py`. A different LiteLLM `LETTER_MODEL` can be set in `.env` (see `.env.example`). Hosted models additionally require provider credentials, `LETTER_ALLOW_HOSTED=true`, and per-use consent in the UI. They receive letter text and may incur costs. The rules, not the model, determine which dates may be exported. A draft is never sent.

## Architecture

```mermaid
flowchart LR
  Upload --> PDF[Local PDF text or Tesseract OCR]
  PDF --> Fields[Fields and matching source text]
  Fields --> Review[Human review]
  Review --> ICS[Calendar file]
  Review --> Reply[Editable German reply]
  PDF -->|explicit opt-in| Model[Additional explanation]
```

## Roadmap

German month-name deadlines, per-page evidence highlighting, and more sender layouts. Unlabelled subjects, partial OCR, relative dates and unusual letter formats need human interpretation.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Do not submit a real official letter, even in a bug report.

## License

[MIT](LICENSE).
