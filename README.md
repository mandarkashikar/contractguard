# ContractGuard

An AI-powered contract risk review agent that flags dangerous clauses across three categories: auto-renewal traps, hidden fees, and data sharing risks.

Built as an MVP demo in a single session.

## What it does

Paste in any contract and ContractGuard will:
- Identify risky clauses with exact quotes
- Explain the risk in plain English
- Score each category 1–10 (Low / Medium / High / Critical)
- Give an overall risk score and summary

## Risk categories

| Category | What it catches |
|---|---|
| Auto-renewal | Automatic rollover clauses, short cancellation windows, price escalation on renewal |
| Fees | Early termination penalties, hidden charges, unilateral price increase rights |
| Data sharing | Third-party data sales, opt-out defaults, indefinite retention, behavioral profiling |

## Stack

- **Backend:** Python + Flask — receives contract text, runs analysis, returns JSON
- **Frontend:** Single HTML file — renders the risk report in the browser
- **AI:** OpenRouter API (meta-llama/llama-3.3-70b-instruct) via the OpenAI Python SDK

## Running locally

```bash
pip install flask openai
python app.py
```

Then open [http://localhost:5050](http://localhost:5050).

## CLI mode

You can also run the agent directly from the terminal:

```bash
python contract_agent.py contract.txt
# or pipe text directly
cat contract.txt | python contract_agent.py
```

## Project structure

```
contractguard/
├── app.py                  # Flask server + preset demo data
├── contract_agent.py       # Standalone CLI agent
└── templates/
    └── index.html          # Full UI (single file)
```

## Roadmap

- [ ] Live AI analysis (replace presets with real API call)
- [ ] PDF and DOCX upload support
- [ ] Export report as PDF
- [ ] Clause-level risk highlighting in the contract text
- [ ] Additional risk categories (IP ownership, jurisdiction, indemnification)
