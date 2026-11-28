"""Shared Playwright steps for the Lumen Desk demo (local stack only: http://localhost:8080)."""
from __future__ import annotations

import secrets
import time
from pathlib import Path

BASE = "http://localhost:8080"
HELPER = "http://localhost:8025"
KIT = Path(__file__).resolve().parents[2] / "demo-kit"
# Local test account, created fresh on each run against the dev stack only.
TEST_PASSWORD = "lumen-demo-" + secrets.token_hex(4)

UPLOADS = [
    ("01_billing.csv", "Billing / MRR"),
    ("02_accounting_pnl.csv", "Accounting: P&L by month"),
    ("03_cash.csv", "Cash balance"),
    ("04_team_roster.csv", "Team roster (payroll)"),
    ("05_budget_fy2026.csv", "Annual budget"),
    ("06_hiring_plan.csv", "Hiring plan"),
    ("07_ad_spend.csv", "Ad spend by channel"),
    ("08_crm_leads.csv", "CRM leads"),
    ("09_customer_feedback.csv", "Customer feedback"),
    ("10_product_usage.csv", "Product usage"),
]


def wait_ready(page, path: str, marker: str = ".finding, .card", timeout: float = 900) -> None:
    """Load a page until the analysis is done (pages answer 'Your team is working' while it runs)."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        page.goto(BASE + path, wait_until="networkidle")
        txt = page.inner_text("body")
        if "is working" not in txt and "refresh on its own" not in txt and "Application error" not in txt:
            return
        time.sleep(8)
    raise TimeoutError(path)
