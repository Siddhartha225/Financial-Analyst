from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

_TEMPLATES_DIR = Path(__file__).parent / "templates"
_TEMPLATE_NAME = "report_template.html"


def _make_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
    )
    return env


def render_html(report_data: dict) -> str:
    env = _make_env()
    template = env.get_template(_TEMPLATE_NAME)
    generated_at_display = _format_display_date(report_data.get("generated_at", ""))
    return template.render(report_data=report_data, generated_at_display=generated_at_display)


def html_to_pdf(html_str: str, output_path: Path) -> Path:
    from weasyprint import HTML  # imported lazily — heavy import

    HTML(string=html_str, base_url=str(_TEMPLATES_DIR)).write_pdf(str(output_path))
    return output_path


def render_report_pdf(
    report_data: dict,
    pdf_path: Path,
    html_path: Path | None = None,
) -> tuple[Path, Path]:
    html_str = render_html(report_data)

    if html_path is None:
        html_path = pdf_path.with_suffix(".html")

    html_path.write_text(html_str, encoding="utf-8")
    html_to_pdf(html_str, pdf_path)
    return pdf_path, html_path


def _format_display_date(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%d %b %Y, %H:%M %Z").strip()
    except Exception:
        return iso_str
