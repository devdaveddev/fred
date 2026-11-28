"""Record the demo against the local stack. Usage: python3 record.py VOICE_DIR OUT_DIR [email]
Writes OUT_DIR/raw.webm, OUT_DIR/marks.json (scene start/end in video seconds) and OUT_DIR/text/*.txt."""
from __future__ import annotations

import base64
import json
import shutil
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from flow import BASE, HELPER, KIT, TEST_PASSWORD, UPLOADS, wait_ready

VOICE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
EMAIL = sys.argv[3] if len(sys.argv) > 3 else "lena@lumendesk.test"
DUR = json.loads((VOICE / "durations.json").read_text())
W, H = 1600, 900
PAD = 0.7  # breath after each scene's narration
LEAD = 0.35  # the voice starts this long into each scene (edit.py uses the same)

CURSOR = """
(() => {
  const add = () => {
    if (document.getElementById('__c')) return;
    const c = document.createElement('div'); c.id = '__c';
    c.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l16 9-7 2-3 7z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, {position:'fixed', left:'0', top:'0', zIndex:2147483647, pointerEvents:'none',
      transform:'translate(-100px,-100px)', filter:'drop-shadow(0 2px 4px rgba(0,0,0,.5))'});
    document.documentElement.appendChild(c);
    const x = window.__cx ?? -100, y = window.__cy ?? -100; c.style.transform = `translate(${x - 4}px,${y - 2}px)`;
  };
  document.addEventListener('mousemove', e => { window.__cx = e.clientX; window.__cy = e.clientY; add();
    document.getElementById('__c').style.transform = `translate(${e.clientX - 4}px,${e.clientY - 2}px)`; }, true);
  document.addEventListener('mousedown', e => { const r = document.createElement('div');
    Object.assign(r.style, {position:'fixed', left:(e.clientX-18)+'px', top:(e.clientY-18)+'px', width:'36px', height:'36px',
      borderRadius:'50%', border:'2px solid #a3a0ff', zIndex:2147483646, pointerEvents:'none', transition:'all .45s ease-out'});
    document.documentElement.appendChild(r);
    requestAnimationFrame(() => { r.style.transform = 'scale(1.8)'; r.style.opacity = '0'; });
    setTimeout(() => r.remove(), 600); }, true);
  window.addEventListener('DOMContentLoaded', add);
})();
"""

marks: list[dict] = []
T0 = 0.0


def now() -> float:
    return time.time() - T0


def sleep(sec: float) -> None:
    """Wait while letting Playwright deliver screencast frames (time.sleep would starve them)."""
    if sec > 0:
        PUMP[0](sec * 1000)


PUMP = [lambda ms: sleep(ms / 1000)]


class Scene:
    def __init__(self, sid: str):
        self.sid, self.dur, self.cues = sid, DUR[sid]["dur"], DUR[sid]["cues"]
        self.need = self.dur + LEAD + PAD

    def cue_at(self, k: int) -> float:
        """Seconds into the scene at which sentence k starts being spoken."""
        return LEAD + self.cues[k]

    def cue(self, k: int, early: float = 0.0) -> None:
        """Wait for sentence k (minus `early`, e.g. so a page has loaded by the time it's named)."""
        self.at(self.cue_at(k) - early)

    def __enter__(self):
        self.t = now()
        print(f"[{self.t:6.1f}] {self.sid}", flush=True)
        return self

    def at(self, sec: float) -> None:
        """Wait until `sec` seconds into this scene's narration."""
        sleep(self.t + sec - now())

    def __exit__(self, *exc):
        if exc[0] is None:
            self.at(self.need)
            marks.append({"id": self.sid, "start": round(self.t, 2), "end": round(now(), 2)})
        return False


def run() -> None:
    global T0
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "text").mkdir(exist_ok=True)
    vids = OUT / "vids"
    shutil.rmtree(vids, ignore_errors=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": W, "height": H}, color_scheme="dark")
        ctx.add_init_script(CURSOR)
        pg = ctx.new_page()
        PUMP[0] = pg.wait_for_timeout
        frames = OUT / "frames"
        shutil.rmtree(frames, ignore_errors=True)
        frames.mkdir()
        index: list[tuple[float, str]] = []
        cdp = ctx.new_cdp_session(pg)

        def on_frame(ev):
            ts = ev["metadata"].get("timestamp") or time.time()
            name = f"{len(index):06d}.jpg"
            (frames / name).write_bytes(base64.b64decode(ev["data"]))
            index.append((ts, name))
            try:
                cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
            except Exception:
                pass

        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 88, "maxWidth": W, "maxHeight": H,
                                          "everyNthFrame": 1})
        T0 = time.time()
        pos = [W / 2, H / 2]

        def glide(loc, steps: int = 28, pause: float = 0.25, strict: bool = False):
            try:
                loc.scroll_into_view_if_needed(timeout=4000)
                bb = loc.bounding_box(timeout=2000)
            except Exception:
                if strict:
                    raise
                print("  (skipped a hover)", flush=True)
                return
            x, y = bb["x"] + min(bb["width"] / 2, 60), bb["y"] + bb["height"] / 2
            pg.mouse.move(x, y, steps=steps)
            pos[:] = [x, y]
            sleep(pause)

        def click(loc):
            glide(loc, strict=True)
            loc.click()

        def scroll(dy: float, secs: float = 1.2):
            n = max(8, int(secs * 40))
            for _ in range(n):
                pg.mouse.wheel(0, dy / n)
                sleep(secs / n)

        def scroll_to(loc, top: float = 110, secs: float = 1.2):
            bb = loc.bounding_box()
            if bb:
                scroll(bb["y"] - top, secs)

        def go(path: str, base: str = BASE):
            pg.goto(base + path, wait_until="networkidle")
            pg.mouse.move(*pos)
            sleep(0.3)

        def dump(name: str):
            (OUT / "text" / f"{name}.txt").write_text(pg.inner_text("body"))

        # warm the pages so the recording isn't waiting on first compiles
        for path in ["/", "/login", "/signup"]:
            pg.goto(BASE + path)
        go("/")
        with Scene("intro") as s:
            pg.mouse.move(W * 0.35, H * 0.45, steps=40)
            s.cue(1, 0.2)
            scroll(380, 2.5)  # "You pay twice" section
            s.cue(4)
            scroll(-380, 2)

        with Scene("landing") as s:
            cards = pg.locator(".lp-card")
            scroll_to(cards.first, 120, 1.8)
            n = cards.count()
            gap = (s.cue_at(2) - s.cue_at(0) - 2.5) / n
            for i in range(n):  # add the roles while they're named
                s.at(s.cue_at(0) + 2.5 + i * gap)
                click(cards.nth(i))
            s.cue(2, -0.6)
            click(pg.locator(".lp-pickbar .lp-btn"))
        pg.wait_for_url("**/signup**")

        with Scene("signup") as s:
            pg.mouse.move(*pos)
            for sel, val in (("name", "Lena Ortiz"), ("company", "Lumen Desk"), ("email", EMAIL),
                             ("password", TEST_PASSWORD)):
                click(pg.locator(f"input[name={sel}]"))
                pg.locator(f"input[name={sel}]").press_sequentially(val, delay=45)
            s.cue(2, -0.6)
            click(pg.locator("input[name=demo]"))
            s.cue(3, 1.2)
            click(pg.locator("button.btn.primary.wide"))
            pg.wait_for_url("**/team**", timeout=60000)
            pg.wait_for_load_state("networkidle")
            pg.mouse.move(*pos)
            scroll(260, 1.5)

        go("/kit", HELPER)
        with Scene("files") as s:
            pg.mouse.move(W * 0.5, H * 0.5, steps=20)
            s.cue(1, -1.0)
            total = pg.evaluate("document.body.scrollHeight") - H
            scroll(total, s.cue_at(2) - s.cue_at(1))  # scroll through the files while they're listed

        go("/settings/data")
        with Scene("upload") as s:
            scroll_to(pg.locator(".src-card").first, 140, 1.0)
            for i, (f, label) in enumerate(UPLOADS):
                card = pg.locator(".src-card", has_text=label).first
                bb = card.bounding_box()
                if bb["y"] + bb["height"] > H - 40:
                    scroll(bb["y"] - 160, 0.6)
                glide(card.locator("label.file-btn"), steps=16, pause=0.15)
                with pg.expect_response(lambda r: "/api/imports/" in r.url and r.request.method == "POST",
                                        timeout=180000) as rr:
                    card.locator("input[type=file]").set_input_files(str(KIT / f))
                assert rr.value.ok, (f, rr.value.text())
                pg.mouse.down()
                pg.mouse.up()
                sleep(0.5)
            s.cue(3, 1.2)  # back to the readiness tiles for "every role has what it needs"
            scroll(-pg.evaluate("window.scrollY"), 1.2)
            dump("data")

        t = time.monotonic()
        wait_ready(pg, "/")
        print(f"analysis took {time.monotonic() - t:.0f}s (cut from the video)", flush=True)
        for path in ["/finance", "/accounts", "/voice", "/leads", "/marketing", "/market", "/accuracy"]:
            wait_ready(pg, path)
        go("/")

        with Scene("today") as s:
            dump("today")
            items = pg.locator(".item-title")
            s.cue(1)
            glide(pg.get_by_text("Your team found", exact=False).first, steps=20)
            for txt, k in (("Missing integrations", 2), ("Revenue is", 3), ("Hosting", 4)):
                s.cue(k, 0.1)
                glide(items.filter(has_text=txt).first, steps=20)
            s.at(s.cue_at(4) + 3.2)  # "...the hottest leads"
            glide(items.filter(has_text="leads").first, steps=20)
            s.cue(5, 0.3)
            click(items.filter(has_text="Revenue is").first)
            s.cue(6, 0.3)
            click(pg.locator(".receipt-btn", has_text="show the working").first)
            s.at(s.need - 0.3)
            pg.keyboard.press("Escape")

        go("/finance")
        with Scene("budget") as s:
            dump("finance")
            s.cue(1, 1.2)
            scroll_to(pg.locator("h3", has_text="Revenue bridge"), 90, 1.4)
            for label, at in (("New-logo volume", 2.0), ("New-logo price", 8.5), ("Churn", 11.5)):
                s.at(s.cue_at(1) + at)
                glide(pg.locator(".bench-row", has_text=label).first, steps=24)
            s.cue(2)
            glide(pg.locator(".bench-row", has_text="Total vs plan").first, steps=20)
            s.cue(3, 1.4)
            scroll(-pg.evaluate("window.scrollY"), 0.8)
            scroll_to(pg.get_by_text("What moved and why", exact=False).first, 90, 0.8)
            glide(pg.get_by_text("Hosting (AWS): cost per revenue", exact=False).first, steps=20)

            def point(txt: str):
                loc = pg.get_by_text(txt, exact=False).first
                bb = loc.bounding_box()
                if bb and bb["y"] > H - 200:
                    scroll(bb["y"] - 300, 0.8)
                glide(loc, steps=22)
            s.cue(4, 0.3)
            point("Legal & accounting +")
            s.cue(5, 0.2)
            gap = (s.dur - s.cue_at(5)) / 3
            for i, txt in enumerate(("Marketing payroll", "Engineering payroll", "Sales payroll")):
                s.at(s.cue_at(5) + 2.2 + i * gap)
                point(txt)

        go("/accounts")
        with Scene("analyst") as s:
            dump("accounts")
            s.cue(1, 0.3)
            glide(pg.get_by_text("Top-decile lift").first, steps=26)
            s.at(s.cue_at(1) + 5.5)
            scroll(420, 2.5)
            s.cue(2, 1.4)
            go("/voice")
            dump("voice")
            s.cue(3, 0.2)
            glide(pg.get_by_text("Missing integrations").first, steps=24)
            s.cue(4)
            scroll(380, 2.5)

        go("/leads")
        with Scene("growth") as s:
            dump("leads")
            s.at(s.cue_at(0) + 4.5)  # "a demo request, pricing page visits"
            glide(pg.get_by_text("Requested a demo").first, steps=24)
            s.cue(1, 0.6)
            click(pg.get_by_text("AE fast lane (", exact=False).first)
            s.cue(2, 1.4)
            go("/marketing")
            dump("marketing")
            glide(pg.get_by_text("LinkedIn: daily spend", exact=False).first, steps=24)
            s.cue(3, 1.4)
            go("/market")
            dump("market")
            scroll(500, 4)

        go("/crew")
        with Scene("crew") as s:
            s.cue(1, 0.2)
            glide(pg.locator(".crew-agent").first, steps=24)
            s.cue(3, 0.0)
            s.at(s.cue_at(3) + 3.0)  # "...so I'll run the crew"
            with pg.expect_response(lambda r: r.url.endswith("/crew/run"), timeout=60000):
                click(pg.get_by_role("button", name="Run the crew now"))
            pg.get_by_text("Waiting for you", exact=False).first.wait_for(timeout=60000)
            dump("crew")
            drafts = pg.locator(".crew-item.draft")
            pick = drafts.filter(has_text="Hosting").first if drafts.filter(has_text="Hosting").count() else drafts.first
            scroll_to(pick, 110, 1.4)  # "...and review a draft"
            glide(pick.locator("pre"), steps=26)
            s.cue(4, 0.2)
            glide(pick.locator(".crew-meta"), steps=20)  # "Written by a template"
            s.cue(5, 0.2)
            btn = pick.get_by_role("button", name="Approve", exact=False)
            with pg.expect_response(lambda r: "/approve" in r.url, timeout=60000):
                click(btn)

        go("/", HELPER)
        with Scene("inbox") as s:
            dump("inbox")
            glide(pg.locator(".subj").last, steps=30)
            s.at(3)
            glide(pg.get_by_text("Due ", exact=False).first, steps=24)
            s.cue(1, 0.2)
            glide(pg.get_by_text("Local test inbox", exact=False).first, steps=24)

        go("/documents")
        with Scene("docs") as s:
            s.at(s.cue_at(0) + 2.6)  # "...like a board pack"
            click(pg.locator(".card", has_text="Board pack").get_by_role("button", name="Write it"))
            pg.wait_for_url("**/documents/**", timeout=120000)
            pg.wait_for_load_state("networkidle")
            pg.mouse.move(*pos)
            dump("board_pack")
            glide(pg.get_by_text("numbers trace to your data", exact=False).first, steps=20)
            scroll(700, 3)
            s.cue(1, 1.2)
            go("/accuracy")
            dump("accuracy")
            s.cue(2, 0.3)
            glide(pg.locator("main").get_by_text("Churn risk", exact=True).first, steps=24)
            s.cue(3, 0.4)
            point_misses = pg.get_by_text("Warnings Fred raised", exact=False).first
            scroll_to(point_misses, 300, 1.4)
            glide(point_misses, steps=20)

        marks.append({"id": "_end", "start": round(now(), 2), "end": round(now(), 2)})
        sleep(1)
        cdp.send("Page.stopScreencast")
        ctx.close()
        b.close()
    # frames are timestamped on the wall clock; the video timeline is seconds since T0
    (OUT / "frames.json").write_text(json.dumps([[round(ts - T0, 3), n] for ts, n in index]))
    (OUT / "marks.json").write_text(json.dumps(marks, indent=1))
    print(f"{len(index)} frames")
    print("done", OUT)


if __name__ == "__main__":
    run()
