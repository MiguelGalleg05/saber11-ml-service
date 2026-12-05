"""Gráficos mínimos sin dependencias extra (SVG)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PALETTE = {"0": "#5B6170", "1": "#FF7C1A"}


def save_target_distribution(counts: pd.Series, path: Path) -> None:
    """Dibuja un gráfico de barras sencillo para el reporte del pipeline."""
    counts = counts.astype(int)
    total = max(int(counts.sum()), 1)
    width, height = 640, 360
    chart_height = 240
    bar_width = 150
    gap = 90
    start_x = (width - (bar_width * 2 + gap)) // 2
    labels = {"0": "No alcanza 300", "1": "Alcanza 300+"}

    bars = []
    for index, (label, value) in enumerate(counts.items()):
        key = str(label)
        bar_height = int(chart_height * value / total)
        x = start_x + index * (bar_width + gap)
        y = 290 - bar_height
        color = PALETTE.get(key, "#CB318E")
        bars.append(
            f'<rect x="{x}" y="{y}" width="{bar_width}" height="{bar_height}" '
            f'rx="6" fill="{color}"/>'
            f'<text x="{x + bar_width / 2}" y="{y - 12}" text-anchor="middle" '
            f'font-size="22" font-family="Arial" fill="#16181D">{value:,}</text>'
            f'<text x="{x + bar_width / 2}" y="320" text-anchor="middle" '
            f'font-size="16" font-family="Arial" fill="#5B6170">'
            f"{labels.get(key, key)} ({value / total:.0%})</text>"
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>'
        f'<text x="32" y="40" font-size="20" font-weight="bold" '
        f'font-family="Arial" fill="#16181D">Distribución del target (train)</text>'
        + "".join(bars)
        + "</svg>"
    )
    path.write_text(svg, encoding="utf-8")
