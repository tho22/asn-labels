# asn-labels

Generates printable PDF sheets of ASN (archive serial number) QR-code labels for
[Paperless-ngx](https://docs.paperless-ngx.com/), laid out for **Avery Zweckform L4731REV**
label sheets (25.4 × 10 mm, 7 × 27 = 189 labels per A4 sheet).

Each label contains a QR code (e.g. `ASN00001`) and the same value as plain text.
Numbers continue across sheets, so you can print one sheet at a time and pick up where you left off.

## Requirements

- Python 3
- [reportlab](https://pypi.org/project/reportlab/): `pip install reportlab`

## Usage

```bash
# One sheet starting at ASN 190 -> ASN00190 … ASN00378
python3 asn_labels.py --start 190 -o asn_190.pdf

# Three sheets
python3 asn_labels.py --start 1 --sheets 3 -o asn_001.pdf
```

| Option | Default | Description |
|---|---|---|
| `--start` | `1` | First ASN |
| `--sheets` | `1` | Number of sheets |
| `--prefix` | `ASN` | Prefix inside the QR code |
| `--digits` | `5` | Digits incl. leading zeros |
| `--dx` | `1.0` | Horizontal offset in mm, positive = right |
| `--dy` | `0.5` | Vertical offset in mm, positive = down |
| `--pad` | `1.0` | Padding between QR code and label edge in mm |
| `--font-size` | `7.0` | Plain-text font size in pt |
| `--hide-prefix` | off | Print only the number as plain text (QR code keeps the prefix) |
| `--borders` | off | Draw label outlines (for test prints) |
| `-o`, `--output` | `asn_labels.pdf` | Output file |

The QR value is `<prefix><zero-padded number>`. The prefix must match the ASN barcode
prefix configured in Paperless (`PAPERLESS_CONSUMER_ASN_BARCODE_PREFIX`, default `ASN`).

## Printing

**Print at 100 % without any scaling.** Many PDF viewers shrink the page slightly
("fit to page"), which shifts labels by several millimetres towards the bottom of the sheet.
Sending the PDF directly via CUPS avoids this:

```bash
lp -d HP-422 -o InputSlot=Tray1 -o MediaType=Labels -o print-scaling=none asn_190.pdf
```

`MediaType=Labels` tells the printer to handle the sheet as label stock.

## Calibrating for another printer

The default offset (`--dx 1.0 --dy 0.5`) is calibrated for the HP-422. For a different printer:

1. Print a test sheet with outlines on plain paper, without offset:
   ```bash
   python3 asn_labels.py --borders --dx 0 --dy 0 -o test.pdf
   ```
2. Hold it against a label sheet (against the light) and measure the deviation.
3. Adjust `--dx` / `--dy` until the outlines match, then use these values for real prints.

The sheet geometry itself (margins, pitch) follows the Avery specification and is defined
as constants at the top of `asn_labels.py`.

## Credits

Based on the original
[ASN QR Code Label Generator](https://tobiasmaier.info/asn-qr-code-label-generator/)
from tobiasmaier.info.
