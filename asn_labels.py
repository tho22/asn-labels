#!/usr/bin/env python3
"""
ASN-QR-Etiketten für Avery Zweckform L4731REV (25,4 x 10 mm, 7 x 27 = 189 pro A4-Bogen)
mit einstellbarem Druckversatz (Offset) zur Kompensation von Drucker-Toleranzen.

Beispiele:
  # Testdruck auf Normalpapier mit Rahmen, um den Versatz auszumessen
  python3 asn_labels.py --start 1 --borders -o test.pdf

  # Echter Druck auf HP-422 (Versatz dx=1.0 / dy=0.5 ist Default), ohne Skalierung aus Fach 1
  python3 asn_labels.py --start 190 -o asn_190.pdf
  lp -d HP-422 -o InputSlot=Tray1 -o MediaType=Labels -o print-scaling=none asn_190.pdf

  # Anderer Drucker: Versatz neu ausmessen bzw. auf 0 setzen
  python3 asn_labels.py --start 190 --dx 0 --dy 0 -o asn_190.pdf
"""
import argparse

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

# Geometrie L4731REV laut Avery-Spezifikation (alle Werte in mm).
# Hinweis: Manche PDF-Viewer skalieren beim Drucken (~3 %); daher ohne Skalierung
# drucken, z.B. direkt per: lp -o print-scaling=none <datei.pdf>
COLS, ROWS = 7, 27
LABEL_W, LABEL_H = 25.4, 10.0
PITCH_X, PITCH_Y = 27.94, 10.0      # Abstand Etikett-Anfang zu Etikett-Anfang
MARGIN_LEFT, MARGIN_TOP = 8.48, 13.5


def draw_label(c, x, y, text, qr_value, args):
    """x/y = linke untere Ecke des Etiketts in mm (PDF-Koordinaten)."""
    if args.borders:
        c.setLineWidth(0.1)
        c.rect(x * mm, y * mm, LABEL_W * mm, LABEL_H * mm)

    # QR-Code: quadratisch, mit Innenabstand (Quiet Zone) zum Etikettenrand
    pad = args.pad
    size = LABEL_H - 2 * pad
    w = QrCodeWidget(qr_value, barLevel="M")
    # barBorder=0: Ruhezone erzeugen wir selbst über 'pad', spart Platz
    w.barBorder = 0
    b = w.getBounds()
    bw, bh = b[2] - b[0], b[3] - b[1]
    d = Drawing(size * mm, size * mm, transform=[size * mm / bw, 0, 0, size * mm / bh, 0, 0])
    d.add(w)
    renderPDF.draw(d, c, (x + pad) * mm, (y + pad) * mm)

    # Klartext rechts neben dem QR-Code
    c.setFont("Helvetica-Bold", args.font_size)
    c.drawString((x + pad + size + 1.0) * mm, (y + LABEL_H / 2) * mm - args.font_size / 3, text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", type=int, default=1, help="erste ASN (Default 1)")
    p.add_argument("--sheets", type=int, default=1, help="Anzahl Bögen (Default 1)")
    p.add_argument("--prefix", default="ASN", help="Präfix im QR-Code (muss zu Paperless passen)")
    p.add_argument("--digits", type=int, default=5, help="Stellen inkl. führender Nullen (Default 5)")
    p.add_argument("--dx", type=float, default=1.0, help="Versatz X in mm, positiv = nach rechts (Default 1.0, kalibriert für HP-422)")
    p.add_argument("--dy", type=float, default=0.5, help="Versatz Y in mm, positiv = nach unten (Default 0.5, kalibriert für HP-422)")
    p.add_argument("--pad", type=float, default=1.0, help="Innenabstand QR zum Rand in mm (Default 1.0)")
    p.add_argument("--font-size", type=float, default=7.0, help="Schriftgröße Klartext in pt")
    p.add_argument("--hide-prefix", action="store_true", help="nur Zahl als Klartext drucken")
    p.add_argument("--borders", action="store_true", help="Etikettenrahmen drucken (Testdruck)")
    p.add_argument("-o", "--output", default="asn_labels.pdf", help="Ausgabedatei")
    args = p.parse_args()

    page_w, page_h = A4
    c = canvas.Canvas(args.output, pagesize=A4)
    c.setTitle(f"ASN-Etiketten ab {args.start}")

    n = args.start
    for _ in range(args.sheets):
        for row in range(ROWS):
            for col in range(COLS):
                x = MARGIN_LEFT + col * PITCH_X + args.dx
                # PDF-Ursprung ist unten links -> von oben herunterrechnen
                y = page_h / mm - MARGIN_TOP - (row + 1) * PITCH_Y - args.dy
                num = f"{n:0{args.digits}d}"
                qr_value = f"{args.prefix}{num}"
                text = num if args.hide_prefix else qr_value
                draw_label(c, x, y, text, qr_value, args)
                n += 1
        c.showPage()
    c.save()
    print(f"{args.output}: ASN {args.start} bis {n - 1} ({args.sheets} Bogen)")


if __name__ == "__main__":
    main()
