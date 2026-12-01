#!/usr/bin/env python3
"""Generira strojno čitljiv cjenik (CSV) i Excel (.xlsx) za web stranicu.

Jedini izvor podataka je lista CJENIK ispod. Nakon svake promjene cijene:
  1. ažuriraj CJENIK (i AZURIRANO),
  2. pokreni:  python3 scripts/build-cjenik.py
  3. uskladi cijene u index.html (sekcija #usluge).

Sidrena cijena = redovna cijena iste usluge na dan 10. 9. 2026.
Tip cijene: "fiksna", "od" (početna cijena), "nakon konzultacija", "po dogovoru".
"""

import csv
import datetime as dt
import pathlib
import zipfile
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "cjenik"
NAZIV = "cjenik-frizerski-salon-m"

PRODAJNO_MJESTO = "Frizerski salon M, Tratinska 38, 10000 Zagreb"
SIDRENI_DATUM = "10.9.2026."
AZURIRANO = dt.date(2026, 11, 30)

# (kategorija, usluga, tip, cijena EUR, sidrena cijena EUR)
CJENIK = [
    ("Šišanje i oblikovanje", "Žensko šišanje", "od", 15, 15),
    ("Šišanje i oblikovanje", "Muško šišanje", "fiksna", 14, 14),
    ("Šišanje i oblikovanje", "Dječje šišanje", "fiksna", 12, 12),
    ("Šišanje i oblikovanje", "Pranje i feniranje", "od", 15, 15),
    ("Šišanje i oblikovanje", "Oblikovanje frizure", "od", 30, 30),
    ("Bojanje kose", "Klasično bojanje", "od", 30, 30),
    ("Bojanje kose", "Bojanje izrasta", "od", 18, 18),
    ("Bojanje kose", "Preljev / toniranje", "od", 15, 15),
    ("Bojanje kose", "Promjena boje", "nakon konzultacija", None, None),
    ("Bojanje kose", "Korekcija boje", "nakon konzultacija", None, None),
    ("Balayage i pramenovi", "Balayage", "od", 70, 70),
    ("Balayage i pramenovi", "Pramenovi", "od", 50, 50),
    ("Balayage i pramenovi", "Babylights", "od", 70, 70),
    ("Balayage i pramenovi", "Face framing", "od", 40, 40),
    ("Balayage i pramenovi", "Posvjetljivanje", "nakon konzultacija", None, None),
    ("Njega i obnova kose", "Njega i regeneracija", "od", 20, 20),
    ("Njega i obnova kose", "Hidratacija", "od", 20, 20),
    ("Njega i obnova kose", "Tretman vlasišta", "od", 20, 20),
    ("Njega i obnova kose", "Detox vlasišta", "od", 20, 20),
    ("Njega i obnova kose", "Intenzivna njega", "od", 30, 30),
    ("Njega i obnova kose", "Botox za kosu", "od", 45, 45),
    ("Njega i obnova kose", "Keratinsko ravnanje", "od", 90, 90),
    ("Njega i obnova kose", "Njega nakon kemijskih tretmana", "po dogovoru", None, None),
    ("Posebne prigode", "Valovi", "od", 15, 15),
    ("Posebne prigode", "Svečana frizura", "od", 30, 30),
    ("Posebne prigode", "Podizanje kose", "od", 30, 30),
    ("Posebne prigode", "Frizure za vjenčanja", "od", 30, 30),
    ("Threading i obrve", "Threading cijelog lica", "fiksna", 20, 20),
    ("Threading i obrve", "Threading obrva", "fiksna", 10, 10),
    ("Threading i obrve", "Threading brade", "fiksna", 7, 7),
    ("Threading i obrve", "Threading nausnica", "fiksna", 8, 8),
    ("Threading i obrve", "Bojanje obrva i trepavica", "fiksna", 5, 5),
]

HEADER = [
    "Prodajno mjesto",
    "Kategorija",
    "Usluga",
    "Tip cijene",
    "Cijena (EUR)",
    f"Sidrena cijena {SIDRENI_DATUM} (EUR)",
    "Valuta",
    "Datum ažuriranja",
]


def money(v):
    return "" if v is None else f"{v:.2f}"


def rows():
    for kat, usl, tip, cijena, sidrena in CJENIK:
        yield [
            PRODAJNO_MJESTO,
            kat,
            usl,
            tip,
            cijena,
            sidrena,
            "EUR",
            AZURIRANO.strftime("%d.%m.%Y."),
        ]


def write_csv(path):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(HEADER)
        for r in rows():
            r = list(r)
            r[4], r[5] = money(r[4]), money(r[5])
            w.writerow(r)


def col(n):
    s = ""
    while n:
        n, rem = divmod(n - 1, 26)
        s = chr(65 + rem) + s
    return s


def cell(ref, value, style=0):
    if value is None or value == "":
        return f'<c r="{ref}" s="{style}"/>'
    if isinstance(value, (int, float)):
        return f'<c r="{ref}" s="{style}"><v>{value}</v></c>'
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'


def write_xlsx(path):
    data = [HEADER] + [list(r) for r in rows()]
    sheet_rows = []
    for i, r in enumerate(data, start=1):
        cells = []
        for j, v in enumerate(r, start=1):
            style = 1 if i == 1 else (2 if j in (5, 6) and v is not None else 0)
            cells.append(cell(f"{col(j)}{i}", v, style))
        sheet_rows.append(f'<row r="{i}">{"".join(cells)}</row>')
    widths = [42, 24, 32, 20, 14, 30, 8, 18]
    cols = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths, 1)
    )
    last = f"{col(len(HEADER))}{len(data)}"
    sheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
        'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
        f"<cols>{cols}</cols><sheetData>{''.join(sheet_rows)}</sheetData>"
        f'<autoFilter ref="A1:{last}"/></worksheet>'
    )
    styles = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00 &quot;€&quot;"/></numFmts>'
        '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="3"><fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FFF3EBDD"/></patternFill></fill></fills>'
        '<borders count="1"><border/></borders>'
        '<cellStyleXfs count="1"><xf/></cellStyleXfs>'
        '<cellXfs count="3"><xf/>'
        '<xf fontId="1" fillId="2" applyFont="1" applyFill="1"/>'
        '<xf numFmtId="164" applyNumberFormat="1"/></cellXfs>'
        "</styleSheet>"
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="Cjenik" sheetId="1" r:id="rId1"/></sheets>'
        '<definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">'
        f"Cjenik!$A$1:${col(len(HEADER))}${len(data)}</definedName></definedNames></workbook>"
    )
    files = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            "</Types>"
        ),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            "</Relationships>"
        ),
        "xl/_rels/workbook.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            "</Relationships>"
        ),
        "xl/workbook.xml": workbook,
        "xl/styles.xml": styles,
        "xl/worksheets/sheet1.xml": sheet,
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / f"{NAZIV}.csv")
    write_xlsx(OUT / f"{NAZIV}.xlsx")
    print(f"Zapisano: cjenik/{NAZIV}.csv i cjenik/{NAZIV}.xlsx ({len(CJENIK)} usluga)")
