#!/bin/bash
cd "$(dirname "$0")"

echo "============================================"
echo "  CFA Digital Library"
echo "  Starting... please wait a moment."
echo "============================================"
echo ""

PYCMD="python3"
if ! command -v python3 &>/dev/null; then
    if command -v python &>/dev/null; then
        PYCMD="python"
    else
        echo "[X] Python was not found on this computer."
        echo "    Please install it from https://www.python.org/downloads"
        echo "    Then run this file again."
        read -p "Press Enter to close..."
        exit 1
    fi
fi
echo "[OK] Found Python ($PYCMD)."

if command -v tesseract &>/dev/null; then
    echo "[OK] Found Tesseract OCR."
else
    echo "[!] Tesseract OCR not found - typed PDFs/Word docs still work fine."
    echo "    Scanned/photographed pages need it. Optional: brew install tesseract"
    echo ""
fi

$PYCMD -m pip install flask pypdf scikit-learn pymupdf pytesseract Pillow python-docx requests --quiet --break-system-packages 2>/dev/null || \
$PYCMD -m pip install flask pypdf scikit-learn pymupdf pytesseract Pillow python-docx requests --quiet

echo ""
echo "Opening your browser shortly..."
echo "(If semantic search is enabled, this can take up to 30 seconds to start"
echo " the first time each run - that is normal, not frozen. If the page shows"
echo " an error, just wait a bit and refresh it.)"
echo ""
( sleep 6 && (open http://127.0.0.1:5000 2>/dev/null || xdg-open http://127.0.0.1:5000 2>/dev/null) ) &
$PYCMD app.py
