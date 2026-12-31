"""Render the prospective private-chat timing comparison."""
import csv
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(name):
    with (ROOT / "evidence" / "interleaved" / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


records = read_csv("prospective-monitoring.csv")
clicks = read_csv("prospective-clicks.csv")
W, H = 1200, 590
LEFT, RIGHT = 215, 740
SPAN = RIGHT - LEFT
svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Private chat timing records and click log</title>
<desc id="desc">ChatGPT Temporary Chat and Claude Incognito are shown in separate panels. Each row shows the browser click, the performance-record estimate, and the report timestamp. Conversation aliases are paired with the redacted conversation IDs.</desc>
<rect width="{W}" height="{H}" rx="12" fill="#f6f7f6"/>
<g font-family="Arial, Helvetica, sans-serif" fill="#182c39">''']


def esc(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size, color="#182c39", weight=400, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{esc(value)}</text>')


def line(x1, y1, x2, y2, color, width=1, dash=None):
    suffix = f' stroke-dasharray="{dash}"' if dash else ""
    svg.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"{suffix}/>')


def x(ms):
    return round(LEFT + SPAN * ms / 90000, 2)


text(32, 40, "Which private chat did each message belong to?", 27, weight=700)
text(32, 68, "The IDs came from the reports. Each bar runs from estimated send to report time. The small triangle marks the click.", 16, "#415864")
for seconds in range(0, 91, 10):
    pos = x(seconds * 1000)
    line(pos, 109, pos, 520, "#d5dede")
    text(pos, 99, f"{seconds}s", 14, "#536671", anchor="middle")

panels = [("ChatGPT", "Temporary Chat", 133, "full reply"), ("Claude", "Incognito", 350, "first token")]
for service, mode, top, milestone in panels:
    colors = ["#006c69", "#9a4222"] if service == "ChatGPT" else ["#2c58a0", "#854486"]
    text(32, top, service, 22, weight=700)
    text(32, top + 23, mode, 16, "#465864")
    text(32, top + 44, "To " + milestone, 15, "#465864")
    for xpos, label in zip((885, 1030, 1150), ("Click (ms)", "Estimate (ms)", "Gap (ms)")):
        text(xpos, top + 17, label, 15, "#415864", 700, "end")
    service_records = sorted(
        (r for r in records if r["service"] == service),
        key=lambda r: float(r["date_ms"]) - float(r["duration_ms"]),
    )
    service_clicks = sorted(float(r["click_ms"]) for r in clicks if r["service"] == service)
    aliases = {}
    for index, record in enumerate(service_records):
        estimate = float(record["date_ms"]) - float(record["duration_ms"])
        report = float(record["date_ms"])
        click = service_clicks[index]
        conversation = record["conversation"]
        alias = aliases.setdefault(conversation, chr(ord("A") + len(aliases)))
        color = colors[(ord(alias) - ord("A")) % len(colors)]
        row = top + 70 + index * 31
        click_x, estimate_x, report_x = x(click), x(estimate), x(report)
        line(estimate_x, row, report_x, row, color, 4)
        svg.append(f'<polygon points="{click_x},{row - 5} {click_x + 5},{row - 12} {click_x - 5},{row - 12}" fill="#536671"/>')
        svg.append(f'<circle cx="{estimate_x}" cy="{row}" r="4.5" fill="{color}"/>')
        line(report_x, row - 7, report_x, row + 7, color, 3)
        text(32, row + 5, f"Chat {alias} · {conversation}", 16, color, 700)
        for xpos, label in zip((885, 1030, 1150), (f"{click:,.0f}", f"{estimate:,.1f}", f"{estimate-click:+.1f}")):
            text(xpos, row + 5, label, 16, "#304955", anchor="end")

line(32, 320, 1155, 320, "#c8d2d6")
text(32, 556, "Each service had its own chats A and B. Four paired clicks on one computer. The largest gap was 76 ms.", 16, "#415864")
svg.append("</g></svg>")
Path(__file__).with_name("private-turns.svg").write_text("\n".join(svg) + "\n")
