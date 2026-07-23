CFA Digital Library — Setup Instructions
==========================================

EASIEST WAY TO RUN IT
----------------------
Just double-click:
  - Windows: START_LIBRARY_WINDOWS.bat
  - Mac/Linux: START_LIBRARY_MAC_LINUX.command

A window will open and do everything for you, then your browser will open
automatically to the app. The first time you run it, it needs internet to
install a few small packages - after that, it works fully offline.

If nothing happens when you double-click it on Windows: right-click the
file -> "Run as administrator", or right-click -> "Open with" -> "Command Prompt".

MANUAL WAY (if you prefer typing commands yourself)
-----------------------------------------------------
1. Install Python 3 if you haven't already (python.org/downloads).
2. Open a terminal in this folder and run:
   pip install flask pypdf scikit-learn pymupdf pytesseract Pillow python-docx
3. Run the app:
   python app.py
4. Open http://127.0.0.1:5000 in your browser.

SUPPORTED FILE TYPES
----------------------
PDF, Word (.docx), plain text (.txt/.md), and scanned/photographed pages
(as a PDF or as a plain image - .jpg/.png/.tiff/etc). Anything else shows
a clear "not supported" message instead of silently failing.

Reading SCANNED pages (photos, not typed text) needs one extra thing:
Tesseract OCR - a small, free, offline text-recognition tool (not an AI
model). Typed PDFs and Word docs work without it. To add scanned-document
support:
  - Windows: install from https://github.com/UB-Mannheim/tesseract/wiki
  - Mac: brew install tesseract
Do this while you still have internet; it works offline forever after.

OPTIONAL: ENABLE REAL SEMANTIC SEARCH
----------------------------------------
By default the app uses keyword search, which works immediately with no
extra setup. To upgrade to real semantic search (finds meaning, not just
matching words), run this ONE TIME while this laptop still has internet:
   pip install sentence-transformers
   python setup_model.py
This downloads a small (~90MB) model once. After that, it works offline.

IMPORTANT - if you do this upgrade: the app will then take about 20-30
seconds to start up EVERY time you run it (not just the first time) - this
is normal Python library loading, not a bug. If the page shows a connection
error right after starting, just wait a bit and refresh it.
