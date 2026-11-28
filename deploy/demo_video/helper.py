"""Demo helper for recording: a local test inbox (SMTP on :1025, viewer on :8025/) and a data-files viewer
(:8025/kit) for the demo-kit CSVs. Local only; nothing here is part of Fred."""
from __future__ import annotations

import csv
import email
import html
import io
import socketserver
import sys
import threading
from datetime import datetime
from email import policy
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

KIT = Path(sys.argv[1] if len(sys.argv) > 1 else "/kit")
INBOX: list[dict] = []
LOCK = threading.Lock()

CSS = """
*{box-sizing:border-box}body{margin:0;background:#050506;color:#f4f3ef;font:15px/1.5 'Inter Tight','DejaVu Sans',sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:36px 28px}h1{font-weight:500;letter-spacing:-.03em;font-size:34px;margin:0 0 6px}
.muted{color:#8d8c95}.tag{display:inline-block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:#a3a0ff;margin-bottom:10px}
.card{background:#0e0e12;border:1px solid #22222b;border-radius:14px;padding:16px 18px;margin:12px 0}
table{border-collapse:collapse;width:100%;font-size:12px;font-family:'DejaVu Sans',sans-serif;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:5px 8px;border-bottom:1px solid #1d1d23;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:220px}
th{color:#a3a0ff;font-weight:500}.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fname{font-weight:500;font-size:15px}.size{color:#8d8c95;font-size:12px;margin-left:8px}
.mail{display:grid;grid-template-columns:320px 1fr;gap:14px}.item{padding:12px 14px;border-radius:10px;border:1px solid #22222b;margin-bottom:8px}
.item.new{border-color:#6f6cf6;background:#14132a}.subj{font-weight:500}.body{white-space:pre-wrap;font-size:14px;color:#d9d8e2}
"""


def page(title: str, body: str, refresh: bool = False) -> bytes:
    meta = '<meta http-equiv="refresh" content="2">' if refresh else ""
    return (f"<!doctype html><html><head><meta charset='utf-8'>{meta}<title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body><div class='wrap'>{body}</div></body></html>").encode()


def kit_page() -> bytes:
    files = sorted(KIT.glob("*.csv"))
    total = sum(f.stat().st_size for f in files) / 1024
    cards = []
    for f in files:
        rows = list(csv.reader(io.StringIO(f.read_text())))
        head, sample = rows[0], rows[1:5]
        t = "<tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in head) + "</tr>"
        t += "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in sample)
        cards.append(f"<div class='card'><span class='fname'>{f.name}</span><span class='size'>{len(rows) - 1:,} rows · "
                     f"{f.stat().st_size / 1024:.1f} KB</span><div style='overflow:hidden;margin-top:8px'><table>{t}</table></div></div>")
    body = (f"<span class='tag'>Demo data · Lumen Desk (fictional)</span><h1>Ten exports a startup already has</h1>"
            f"<p class='muted'>Billing, the QuickBooks P&amp;L, payroll roster, budget, hiring plan, ad spend, CRM leads, "
            f"customer feedback and product usage. {len(files)} files, {total:.0f} KB in total.</p>"
            f"<div class='grid'>{''.join(cards)}</div>")
    return page("Lumen Desk data files", body)


def inbox_page() -> bytes:
    with LOCK:
        mails = list(reversed(INBOX))
    if not mails:
        body = "<span class='tag'>Local test inbox</span><h1>Inbox</h1><p class='muted'>Waiting for mail…</p>"
        return page("Inbox", body, refresh=True)
    items = "".join(f"<div class='item {'new' if i == 0 else ''}'><div class='subj'>{html.escape(m['subject'])}</div>"
                    f"<div class='muted' style='font-size:12px'>{html.escape(m['from'])} · {m['at']}</div></div>"
                    for i, m in enumerate(mails))
    m = mails[0]
    body = (f"<span class='tag'>Local test inbox</span><h1>Inbox</h1><div class='mail'><div>{items}</div>"
            f"<div class='card'><div class='subj' style='font-size:20px'>{html.escape(m['subject'])}</div>"
            f"<div class='muted' style='margin:4px 0 14px'>From {html.escape(m['from'])} to {html.escape(m['to'])}</div>"
            f"<div class='body'>{html.escape(m['text'])}</div></div></div>")
    return page("Inbox", body, refresh=True)


class Web(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        out = kit_page() if self.path.startswith("/kit") else inbox_page()
        self.send_response(200)
        self.send_header("content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


class Smtp(socketserver.StreamRequestHandler):
    def handle(self):
        w = lambda m: self.wfile.write((m + "\r\n").encode())  # noqa: E731
        w("220 demo-inbox")
        data, buf = False, []
        for raw in self.rfile:
            line = raw.decode(errors="replace").rstrip("\r\n")
            if data:
                if line == ".":
                    data = False
                    msg = email.message_from_string("\r\n".join(buf), policy=policy.default)
                    part = msg.get_body(preferencelist=("plain",)) if msg.is_multipart() else msg
                    with LOCK:
                        INBOX.append({"subject": str(msg["Subject"] or ""), "from": str(msg["From"] or ""),
                                      "to": str(msg["To"] or ""), "at": datetime.now().strftime("%H:%M"),
                                      "text": part.get_content() if part else ""})
                    buf = []
                    w("250 ok")
                else:
                    buf.append(line[1:] if line.startswith("..") else line)
                continue
            cmd = line.upper()
            if cmd.startswith("EHLO") or cmd.startswith("HELO"):
                w("250 demo-inbox")
            elif cmd.startswith("DATA"):
                data = True
                w("354 go")
            elif cmd.startswith("QUIT"):
                w("221 bye")
                return
            else:
                w("250 ok")


if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    threading.Thread(target=socketserver.ThreadingTCPServer(("0.0.0.0", 1025), Smtp).serve_forever, daemon=True).start()
    print("inbox on :8025, smtp on :1025, kit from", KIT, flush=True)
    HTTPServer(("0.0.0.0", 8025), Web).serve_forever()
