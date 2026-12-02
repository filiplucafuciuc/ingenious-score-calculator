#!/bin/sh
# Face PDF-ul din documentatie.html, cu Chrome headless (fără antetul și subsolul browserului).
# Rulare, din orice folder: sh docs/fa_pdf.sh
set -e
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PDF="$PWD/334_Fuciuc_Filip_documentatie.pdf"
"$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$PDF" "file://$PWD/documentatie.html" 2>/dev/null
ls -l "$PDF"
