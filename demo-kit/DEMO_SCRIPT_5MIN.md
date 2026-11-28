# Fred: 5-minute live demo (Lumen Desk, from sign-up to the email ping)

The recorded version of this exact flow is `deploy/demo_video/out/fred-demo.mp4`. To rebuild it, see
`deploy/demo_video/README.md`. To present it live, follow the steps below. **Do** is what you click; **Say** is
what you say.

## Before the call (10 minutes)

- Have this folder (`demo-kit/`) open in a file browser. You'll upload `01`–`10` from it.
- Open https://fred-ejps.onrender.com once so the free server is awake.
- Have your inbox open in a second tab. Use a real email address at sign-up, so the crew's email reaches you.

## 0:00 · Why (landing page, 20 s)
**Do:** open the site and scroll slowly.
**Say:** "Startups pay twice to understand their own numbers: once for the tools, and again for the people who run
them, like a BizOps lead, an analyst and a marketing analyst. Fred is that team, in software."

## 0:20 · Pick the team (15 s)
**Do:** on **Five roles. Pick yours.**, click all five cards, then **Start with these ↗**.
**Say:** "Founder's office, business analyst, market researcher, lead generator, marketing analyst."

## 0:35 · Sign up (20 s)
**Do:** enter your name, the company "Lumen Desk", your email and a password. **Untick** "Start with a demo
company", then **Create workspace**. The five roles are already on **Your team**.
**Say:** "No card and no sales call. I'm bringing my own data, so no demo company."

## 0:55 · Show the data (20 s)
**Do:** show the `demo-kit` folder. Open `01_billing.csv` and `05_budget_fy2026.csv` for a few seconds each.
**Say:** "Ten exports any startup already has: billing, the QuickBooks P&L, cash, the payroll roster, budget and hiring
plan, ad spend, CRM leads, feedback and usage. About 480 KB. Problems are planted in it, and Fred isn't told where."

## 1:15 · Upload (30 s)
**Do:** go to **Data sources → Upload your own data**. On each card, press **Upload CSV** and pick the matching file,
`01` to `10`, in order. Each card shows a ✓ with counts.
**Say:** "Each file is checked as it lands: accounts matched, months counted, the chart of accounts mapped. If a column
were missing, it would say which."

## 1:45 · Today (30 s)
**Do:** open **Today**. On the free server the first analysis takes a minute or two; the page refreshes on its own.
Open **Revenue is $167K below plan YTD**, then **show the working**.
**Say:** "Four things need me, ranked by money at stake. Every number has a receipt: inputs, formula and data snapshot."

## 2:15 · Founder's office (35 s)
**Do:** open **Budget vs actual**. Show **Revenue bridge**, then scroll **What moved and why**.
**Say:** "The $167K gap is split exactly: $131K because 89 customers were won against 100 planned, $19K from price,
and the rest from churn and expansion. Hosting is 29% over plan per revenue dollar since July, a run-rate problem.
The May legal bill was a one-off. Payroll is explained person by person: an unfilled marketing role, an engineer who
left, and a salesperson who started late."

## 2:50 · Business analyst (25 s)
**Do:** **At-risk accounts** (point at *Top-decile lift*), then **Voice of customer**.
**Say:** "A churn model trained on Lumen's own usage. Its riskiest accounts churn at about seven times the base
rate. Missing integrations are behind 31% of the revenue lost to churn."

## 3:15 · Growth roles (25 s)
**Do:** **Leads** → click **AE fast lane**; **Marketing** (the red LinkedIn line); **Market segments**.
**Say:** "38 open leads scored and explained. LinkedIn spend has been more than double normal for 12 days, with leads at a fifth of
usual. Segments come from how customers describe their own business."

## 3:40 · Crew and the email ping (40 s)
**Do:** **Crew** → **Run the crew now**. Under **Waiting for you**, pick the hosting draft and press **Approve: create &
send**. Switch to your inbox and open the email.
**Say:** "Each role is an agent. They turn findings into owned follow-ups with due dates and reminders. I'm in
ask-me-first mode, so I approve it, and it's in my inbox."

## 4:20 · Documents and track record (30 s)
**Do:** **Documents → Board pack → Write it**, scroll. Then **Track record**.
**Say:** "Finished documents, and every number in them is traced; it won't publish one it can't trace. Track record replays the last six month-ends
with only the data Fred had at the time, misses included."

## 4:50 · Close (10 s)
**Say:** "Single sign-on, an audit log, export or delete at any time. Five roles, ten files, every number traceable."

## If something goes wrong
- **"Your team is working":** the analysis is still running. Talk over the previous screen; it refreshes itself.
- **No email:** check spam. The sender is the Brevo address configured on Render.
- **Fast-lane count differs from the recording:** it's computed from the CSVs on the day, so say the number on screen.
