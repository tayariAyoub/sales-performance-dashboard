"""CSV, Excel, HTML, PDF, and screenshot reporting."""

from __future__ import annotations
import csv
import html
from pathlib import Path
from typing import Any
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from .config import TITLE


def export_csv(records: list[dict[str, Any]], path: str | Path) -> Path:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    fields = list(records[0]) if records else []
    with target.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(records)
    return target


def export_excel(records: list[dict[str, Any]], summary: dict[str, float], path: str | Path) -> Path:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook(); sheet = workbook.active; sheet.title = "Report"
    headers = list(records[0]) if records else ["No data"]
    sheet.append(headers)
    for row in records: sheet.append([row.get(field) for field in headers])
    for cell in sheet[1]:
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(horizontal="center")
    sheet.freeze_panes = "A2"; sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    for column in sheet.columns:
        width = min(max(len(str(cell.value or "")) for cell in column) + 3, 34)
        sheet.column_dimensions[column[0].column_letter].width = max(width, 12)
    dashboard = workbook.create_sheet("Summary")
    dashboard.append([TITLE]); dashboard["A1"].font = Font(size=18, bold=True, color="1F4E78")
    dashboard.append(["Metric", "Value"])
    for label, value in summary.items(): dashboard.append([label, value])
    dashboard.column_dimensions["A"].width = 30; dashboard.column_dimensions["B"].width = 18
    workbook.save(target); return target


def export_html(records: list[dict[str, Any]], summary: dict[str, float], path: str | Path) -> Path:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    headers = list(records[0]) if records else []
    cards = "".join(f"<div class='card'><strong>{html.escape(k)}</strong><span>{v:,.2f}</span></div>" for k,v in summary.items())
    head = "".join(f"<th>{html.escape(h.replace('_',' ').title())}</th>" for h in headers)
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(row.get(h,'')))}</td>" for h in headers) + "</tr>" for row in records)
    target.write_text(f"""<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(TITLE)}</title>
    <style>body{{font-family:Arial;margin:32px;color:#17202a}}h1{{color:#1f4e78}}.cards{{display:flex;gap:14px;flex-wrap:wrap}}
    .card{{background:#eaf2f8;padding:16px;border-radius:8px;min-width:160px}}.card span{{display:block;font-size:24px;margin-top:8px}}
    table{{border-collapse:collapse;width:100%;margin-top:24px}}th{{background:#1f4e78;color:white}}th,td{{padding:9px;border-bottom:1px solid #ccd6dd;text-align:left}}</style>
    </head><body><h1>{html.escape(TITLE)}</h1><div class='cards'>{cards}</div><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    return target


def export_pdf(records: list[dict[str, Any]], path: str | Path) -> Path:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    headers = list(records[0]) if records else ["No data"]
    data = [[field.replace("_", " ").title() for field in headers]]
    data += [[str(row.get(field, ""))[:28] for field in headers] for row in records]
    document = SimpleDocTemplate(str(target), pagesize=landscape(A4), title=TITLE, leftMargin=32, rightMargin=32, topMargin=28)
    styles = getSampleStyleSheet()
    title = Paragraph(TITLE, styles["Title"])
    subtitle = Paragraph("Generated business report", styles["Normal"])
    table = Table(data, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),7),("GRID",(0,0),(-1,-1),0.25,colors.lightgrey),
        ("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#EAF2F8")])]))
    document.build([title, subtitle, Spacer(1, 16), table]); return target


def create_preview(summary: dict[str, float], alerts: list[str], path: str | Path) -> Path:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1200, 700), "#F5F7FA"); draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype("arial.ttf", 44); body_font = ImageFont.truetype("arial.ttf", 24); value_font = ImageFont.truetype("arialbd.ttf", 34)
    draw.rectangle((0,0,1200,95), fill="#1F4E78"); draw.text((45,24), TITLE, fill="white", font=title_font)
    x = 45
    for label, value in summary.items():
        draw.rounded_rectangle((x,135,x+330,285), radius=16, fill="white", outline="#CAD5E0", width=2)
        draw.text((x+22,160), label, fill="#34495E", font=body_font); draw.text((x+22,210), f"{value:,.2f}", fill="#1F4E78", font=value_font); x += 365
    draw.text((45,340), "Business alerts", fill="#1F4E78", font=value_font)
    display_alerts = alerts[:5] or ["No active alerts in the sample data."]
    for index, alert in enumerate(display_alerts): draw.text((65,405+index*45), f"- {alert}", fill="#34495E", font=body_font)
    image.save(target); return target
