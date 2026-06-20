"""Command-line interface."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .config import SAMPLE_RECORDS, TITLE
from .reports import create_preview, export_csv, export_excel, export_html, export_pdf
from .service import BusinessService
from .storage import JsonRepository


def build_service(data_file: str | Path) -> BusinessService:
    return BusinessService(JsonRepository(data_file))


def main() -> None:
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--data", default="data/records.json")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo"); sub.add_parser("list"); sub.add_parser("summary"); sub.add_parser("alerts"); sub.add_parser("export")
    add = sub.add_parser("add"); add.add_argument("json_record")
    args = parser.parse_args(); service = build_service(args.data)
    if args.command == "demo":
        service.replace_all(SAMPLE_RECORDS); print(f"Loaded {len(SAMPLE_RECORDS)} sample records.")
    elif args.command == "add":
        print(json.dumps(service.add(json.loads(args.json_record)), indent=2))
    elif args.command == "list": print(json.dumps(service.records(), indent=2))
    elif args.command == "summary": print(json.dumps(service.summary(), indent=2))
    elif args.command == "alerts": print("\n".join(service.alerts()) or "No active alerts.")
    elif args.command == "export":
        records, summary = service.records(), service.summary()
        export_csv(records, "output/report.csv"); export_excel(records, summary, "output/report.xlsx")
        export_html(records, summary, "output/report.html"); export_pdf(records, "output/report.pdf")
        create_preview(summary, service.alerts(), "screenshots/preview.png")
        print("Created CSV, Excel, HTML, PDF, and screenshot reports.")


if __name__ == "__main__":
    main()
