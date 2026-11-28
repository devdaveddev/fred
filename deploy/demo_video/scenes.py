"""The demo's scenes: what the voice says and the caption on screen. Numbers are checked against the recorded run
(record.py dumps each page's text; check.py compares)."""

SCENES = [
    ("intro", "Fred · an analyst team in software",
     "This is Fred. Startups pay twice to understand their own numbers: once for a stack of analytics tools, and "
     "again for the people who run them. A BizOps lead, an analyst, a marketing analyst. Fred is that team, in "
     "software. In the next few minutes I'll sign up as a company, upload its data, and show what each role finds."),
    ("landing", "Five roles, one team",
     "Fred does the work of five non-technical roles: the founder's office, a business analyst, a market "
     "researcher, a lead generator and a marketing analyst. Each card is a role. I'll add all five, and start."),
    ("signup", "Sign up: no card, no sales call",
     "Sign-up takes a name, a company and a password. I'm Lena, founder of Lumen Desk, a helpdesk software "
     "company. I'll untick the demo company, because we're bringing our own data. The five roles are already "
     "on the team."),
    ("files", "The data: 10 exports a startup already has",
     "Here's that data. Ten ordinary exports: billing, the QuickBooks profit and loss, the bank balance, the "
     "payroll roster, the annual budget and hiring plan, ad spend, CRM leads, customer feedback and product usage. "
     "Under half a megabyte. Problems are planted in it, and Fred isn't told where."),
    ("upload", "Upload: each file checked as it lands",
     "In Data sources, each card takes one file, and I'll upload them in order. Each one is checked as it "
     "lands: accounts matched, months counted, the chart of accounts mapped to revenue, cost of revenue and "
     "payroll by department. If a column were missing, it would say which. Now every role has what it needs."),
    ("today", "Today: the morning briefing",
     "This is Today, the morning briefing. Four things need Lena, ranked by money at stake. Customers are "
     "leaving over missing integrations. Revenue is a hundred and sixty-seven thousand dollars behind plan. "
     "Hosting cost per revenue dollar is drifting, and the hottest leads belong with a salesperson today. Every "
     "number has a receipt. Show the working opens the inputs, the formula and the data it came from."),
    ("budget", "Founder's office · budget vs actual",
     "Budget versus actual is the founder's office at month end. The revenue gap is split exactly: a hundred and "
     "thirty-one thousand because eighty-nine customers were won against a hundred planned, nineteen thousand "
     "from lower prices, and the rest from churn and expansion. The pieces add up to the total. Hosting is a "
     "run-rate problem: twenty-nine percent over plan per revenue dollar since July. The legal bill in May was a "
     "one-off. And payroll is explained person by person: a marketing role never filled, an engineer who left, "
     "and a salesperson who started late."),
    ("analyst", "Business analyst · churn and voice of customer",
     "The business analyst trains a churn model on Lumen's own usage. Tested on months it never saw, the "
     "accounts it ranks riskiest churn at about seven times the base rate, each with a reason and a play. "
     "Voice of customer reads every exit survey. Missing integrations are behind thirty-one percent of the "
     "revenue lost to churn. That's a roadmap decision, with the quotes to back it."),
    ("growth", "Lead generator · marketing analyst · market researcher",
     "The lead generator scores all thirty-eight open leads and explains each one: a demo request, pricing page "
     "visits, company size. The strongest go straight to the fast lane. The marketing analyst caught LinkedIn spend at more "
     "than double its normal rate for twelve days, with leads at a fifth of usual. And the market researcher "
     "groups customers by how they describe their own business, to show which segments stay and pay."),
    ("crew", "The crew: each role is an agent",
     "Now the crew. Each role is an agent. Every morning they turn findings into owned follow-ups, and remind "
     "people before and after due dates. This workspace is in ask-me-first mode, so I'll run the crew and review "
     "a draft. Here the agents write from templates; with an API key they write with CrewAI and Claude, and a "
     "guard blocks any figure that doesn't trace back to Fred's analysis. I'll approve this one."),
    ("inbox", "The email ping",
     "And there it is in Lena's inbox, seconds later, with the owner, the due date and the next step. This is a "
     "local test inbox for the recording. The hosted version sends real email."),
    ("docs", "Documents and track record",
     "Documents turns the same analysis into finished work, like a board pack, and refuses to publish a number "
     "it can't trace. And before anyone trusts it, Track record replays the last six month ends using only the "
     "data Fred had at the time. The accounts it ranked riskiest churned at many "
     "times the overall rate. It shows its misses too."),
    ("outro", "fred-ejps.onrender.com",
     "Single sign-on, an audit log, and export or delete at any time. Five roles, ten files, every number "
     "traceable. That's Fred."),
]
