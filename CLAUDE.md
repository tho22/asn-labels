# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Single-file Python CLI (`asn_labels.py`) that generates a PDF of ASN (archive serial number) QR-code labels for Paperless-ngx, laid out for Avery Zweckform **L4731REV** label sheets (25.4 × 10 mm labels, 7 columns × 27 rows = 189 per A4 sheet). User-facing strings, help texts and comments in the script are German.

## Commands

Only dependency is `reportlab` (`pip install reportlab`). There is no build, lint config or test suite.

```bash
# Test print on plain paper with label borders, to measure printer offset
python3 asn_labels.py --start 1 --borders -o test.pdf

# Real print on HP-422 (default offset dx=1.0/dy=0.5 applies), unscaled, tray 1
python3 asn_labels.py --start 190 -o asn_190.pdf
lp -d HP-422 -o InputSlot=Tray1 -o MediaType=Labels -o print-scaling=none asn_190.pdf

python3 asn_labels.py --help
```

Verify changes by generating a PDF with `--borders` and inspecting it.

## Architecture / key details

- **Sheet geometry** is defined by module constants (`COLS`, `ROWS`, `LABEL_W/H`, `PITCH_X/Y`, `MARGIN_LEFT/TOP`, all in mm) taken from the Avery spec. These are correct as-is: a test print showed that misalignment came from PDF viewers scaling the page (~3 %), not from the geometry — print unscaled, e.g. `lp -d HP-422 -o print-scaling=none file.pdf`. The remaining printer-specific offset is the `--dx 1.0` / `--dy 0.5` default, calibrated on label sheets for HP-422; other printers need their own values (or `--dx 0 --dy 0`). Supporting a different label sheet means changing these constants.
- **Coordinates**: everything is computed in mm and multiplied by `reportlab.lib.units.mm` only at draw time. PDF origin is bottom-left, so `main()` computes `y` downward from the top margin; consequently positive `--dy` moves labels *down* (it is subtracted).
- **Numbering** runs row-major across all sheets, continuing from `--start`; one `c.showPage()` per sheet.
- **QR value** is `f"{prefix}{number:0{digits}d}"` (default `ASN00001`). The prefix must match the ASN prefix configured in Paperless (`PAPERLESS_CONSUMER_ASN_BARCODE_PREFIX`) — don't change the default format casually.
- **QR rendering** (`draw_label`): `QrCodeWidget` with `barBorder = 0` (quiet zone is provided by `--pad` instead) and error level `M`, scaled into a square of `LABEL_H - 2*pad` via a `Drawing` transform. The plain-text number is drawn to the right of the QR code; with 10 mm label height and 25.4 mm width, space is tight, so changes to `--pad`, `--font-size` or `--digits` defaults need a visual check for overflow.
