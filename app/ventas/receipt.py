"""PDF receipt generation from HTML templates via WeasyPrint."""

from __future__ import annotations

import asyncio
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from app.ventas.models import Venta

_TEMPLATES_DIR = Path(__file__).parent / "templates"
_env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=True)


def _render_recibo_html(venta: Venta) -> str:
    """Render the receipt HTML template with sale data."""
    template = _env.get_template("recibo.html")
    return template.render(venta=venta)


def _generate_pdf(html: str) -> bytes:
    """Synchronously generate PDF bytes from HTML via WeasyPrint.

    WeasyPrint is synchronous; this function is designed to be run
    in a thread executor to avoid blocking the async event loop.
    """
    from weasyprint import HTML as WeasyPrintHTML

    doc = WeasyPrintHTML(string=html)
    return doc.write_pdf()


async def generar_recibo(venta: Venta) -> bytes:
    """Generate a PDF receipt for the given sale.

    Runs the synchronous WeasyPrint in a thread pool executor
    to keep the event loop responsive.
    """
    from app.core.config import settings

    html = _render_recibo_html(venta)

    # WeasyPrint is CPU-bound; run in thread pool
    loop = asyncio.get_running_loop()
    pdf_bytes = await loop.run_in_executor(None, _generate_pdf, html)
    return pdf_bytes
