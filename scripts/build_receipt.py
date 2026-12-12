"""Generate assets/receipt.svg, the hero image of the profile README.

Edit the data constants below and re-run:

    python3 scripts/build_receipt.py

The SVG is rendered by GitHub as an <img>, so it cannot load web fonts or
run JavaScript. Text uses system monospace fonts; motion is pure CSS inside
the SVG and is disabled for viewers with prefers-reduced-motion.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "receipt.svg"

HEADER_TITLE = "RISHI'S"
HEADER_LINES = ["cs @ santa clara · sf, ca", "open weekends, mostly at hackathons"]

# (name, result, note) — note is the small grey line under the item.
HACKATHON_ITEMS = [
    ("toolforge", "2ND", "snowflake × llama lounge"),
    ("rustforge", "HM", "openai × modal · 446–548× faster"),
    ("cineflow", "1ST", "aic × adobe express"),
    ("hack-a-stack", "BEST TENCENT", "scu"),
    ("mi agent framework", "FINALIST", "a10 hackathon"),
]
SIDE_PROJECTS = ["lectra", "zip-rc (paper impl)", "in-transit"]
CURRENT_ROLE = ("CURRENTLY", "perplexity", "campus strategist")
PAID_IN = "paid in: python · pytorch · modal · vllm"
FOOTER_LINES = ["thanks for stopping by.", "no refunds on side projects."]

CANVAS_WIDTH = 520
PAPER_LEFT = 30
PAPER_WIDTH = 460
TEXT_LEFT = PAPER_LEFT + 32
TEXT_RIGHT = PAPER_LEFT + PAPER_WIDTH - 32
CENTER_X = PAPER_LEFT + PAPER_WIDTH // 2
LINE_GAP = 22
NOTE_GAP = 18
SECTION_GAP = 30
ZIGZAG_TOOTH = 10

INK = "#1b1b1b"
MUTED = "#6b6b6b"
PAPER = "#fbfaf6"
FONT_STACK = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# Widths of alternating bar/space pairs; fixed so the barcode never changes between builds.
BARCODE_WIDTHS = [3, 1, 2, 1, 1, 2, 4, 1, 1, 1, 3, 2, 1, 1, 2, 1, 4, 2, 1, 1, 2, 1,
                  3, 1, 1, 2, 2, 1, 1, 1, 4, 1, 2, 2, 1, 1, 3, 1, 1, 2, 2, 1]


def text(x: int, y: int, content: str, size: int = 14, anchor: str = "start",
         weight: str = "400", fill: str = INK) -> str:
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}">{escape(content)}</text>')


def dashed_rule(y: int) -> str:
    return (f'<line x1="{TEXT_LEFT}" y1="{y}" x2="{TEXT_RIGHT}" y2="{y}" '
            f'stroke="#9a9a9a" stroke-dasharray="4 4"/>')


def barcode(y: int, height: int = 44) -> str:
    total_width = sum(BARCODE_WIDTHS)
    x = CENTER_X - total_width // 2
    bars = []
    for index, width in enumerate(BARCODE_WIDTHS):
        if index % 2 == 0:
            bars.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{INK}"/>')
        x += width
    return "".join(bars)


def zigzag_paper_path(bottom: int) -> str:
    right = PAPER_LEFT + PAPER_WIDTH
    points = [f"M{PAPER_LEFT} 0", f"H{right}", f"V{bottom}"]
    x = right
    is_tooth_down = False
    while x > PAPER_LEFT:
        x = max(PAPER_LEFT, x - ZIGZAG_TOOTH)
        y = bottom + ZIGZAG_TOOTH if is_tooth_down else bottom
        points.append(f"L{x} {y}")
        is_tooth_down = not is_tooth_down
    points.append("Z")
    return " ".join(points)


def build_body() -> tuple[list[str], int]:
    """Lay out the receipt top to bottom; returns (svg elements, bottom y)."""
    parts = []
    y = 52
    parts.append(text(CENTER_X, y, HEADER_TITLE, size=28, anchor="middle", weight="700"))
    for line in HEADER_LINES:
        y += 22
        parts.append(text(CENTER_X, y, line, size=13, anchor="middle", fill=MUTED))

    y += 20
    parts.append(dashed_rule(y))
    for name, result, note in HACKATHON_ITEMS:
        y += SECTION_GAP
        parts.append(text(TEXT_LEFT, y, name))
        parts.append(text(TEXT_RIGHT, y, result, anchor="end", weight="700"))
        y += NOTE_GAP
        parts.append(text(TEXT_LEFT + 16, y, note, size=12, fill=MUTED))

    y += 18
    parts.append(dashed_rule(y))
    y += 6
    for project in SIDE_PROJECTS:
        y += LINE_GAP
        parts.append(text(TEXT_LEFT, y, project))
        parts.append(text(TEXT_RIGHT, y, "side proj", anchor="end", fill=MUTED))

    y += 18
    parts.append(dashed_rule(y))
    label, value, note = CURRENT_ROLE
    y += SECTION_GAP
    parts.append(text(TEXT_LEFT, y, label, size=16, weight="700"))
    parts.append(text(TEXT_RIGHT, y, value, size=16, anchor="end", weight="700"))
    y += NOTE_GAP
    parts.append(text(TEXT_LEFT, y, note, size=12, fill=MUTED))

    y += 18
    parts.append(dashed_rule(y))
    y += SECTION_GAP
    parts.append(text(CENTER_X, y, PAID_IN, size=13, anchor="middle"))
    y += 16
    parts.append(barcode(y))
    y += 44
    for line in FOOTER_LINES:
        y += 22
        parts.append(text(CENTER_X, y, line, size=12, anchor="middle", fill=MUTED))
    return parts, y + 26


def build_svg() -> str:
    body, paper_bottom = build_body()
    slot_height = 14
    paper_top = slot_height + 6
    canvas_height = paper_top + paper_bottom + ZIGZAG_TOOTH + 30
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_WIDTH}" height="{canvas_height}" viewBox="0 0 {CANVAS_WIDTH} {canvas_height}" role="img" aria-label="Receipt listing Rishi's hackathon results, side projects and current role">
<style>
  text {{ font-family: {FONT_STACK}; }}
  .paper {{ animation: print 2.4s cubic-bezier(0.25, 1, 0.5, 1) both; }}
  @keyframes print {{ from {{ transform: translateY(-{paper_bottom}px); }} to {{ transform: translateY(0); }} }}
  @media (prefers-reduced-motion: reduce) {{ .paper {{ animation: none; }} }}
</style>
<defs>
  <clipPath id="below-slot"><rect x="0" y="{slot_height // 2}" width="{CANVAS_WIDTH}" height="{canvas_height}"/></clipPath>
  <filter id="shadow" x="-10%" y="-5%" width="120%" height="115%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-opacity="0.28"/></filter>
</defs>
<g clip-path="url(#below-slot)">
  <g transform="translate(0 {paper_top})">
    <g class="paper">
      <path d="{zigzag_paper_path(paper_bottom)}" fill="{PAPER}" filter="url(#shadow)"/>
      {"".join(body)}
    </g>
  </g>
</g>
<rect x="10" y="0" width="{CANVAS_WIDTH - 20}" height="{slot_height}" rx="7" fill="#2d2f33"/>
<rect x="24" y="5" width="{CANVAS_WIDTH - 48}" height="4" rx="2" fill="#111"/>
</svg>
"""


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(build_svg(), encoding="utf-8")
    print(f"wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
