# ContractGuard

A contract risk review agent that flags risky clauses in three areas: auto-renewal traps, hidden fees, and data sharing.

Built as an MVP in a single session.

![ContractGuard web demo showing a risk analysis of a sample contract](docs/screenshot.png)

_The web demo with one of the built-in sample contracts. The data shown is made up._

## What is live and what is a demo

This repo has two parts, and they behave differently:

- **Command-line tool (`contract_agent.py`) runs live AI.** You pass in any contract and it calls an LLM through OpenRouter and returns a real analysis. This needs an API key.
- **Web app (`app.py`) is a preset demo.** It ships with three example contracts (a gym membership, a SaaS agreement, and a mobile app ToS) and their pre-written analysis. The web app returns those stored results. It does not send your own contract to a model. Live analysis in the web app is on the roadmap, not built.

So: pasting a new contract and getting a real analysis works from the command line today. The web app is for showing the idea with fixed examples.

## The problem

Consumer and business contracts hide risk in the fine print: auto-renewal with a long cancellation notice, steep early-termination fees, and broad data sharing. Most people sign without reading all of it.

## How it works

The command-line tool sends the contract text and a structured prompt to an LLM and asks for JSON. For each of the three categories it returns the exact risky quotes, a plain-English explanation, and a 1 to 10 score, plus an overall score and a short summary. It then prints a formatted report.

| Category | What it catches |
|---|---|
| Auto-renewal | Automatic rollover, short cancellation windows, price escalation on renewal |
| Fees | Early termination penalties, hidden charges, unilateral price increases |
| Data sharing | Third-party data sales, opt-out defaults, indefinite retention, profiling |

## Key product decisions

- **Deterministic report shape.** The model must return a fixed JSON structure, so the output is consistent and easy to render.
- **Preset web demo, live CLI.** The web app uses fixed examples so anyone can see the idea without an API key, while the command line does the real work.
- **Quote the contract.** Every finding includes the exact text it is based on, so you can check it yourself.

## Run the command-line tool (live AI)

```bash
pip install openai
export OPENROUTER_API_KEY=your_key_here
python contract_agent.py contract.txt
# or pipe text in
cat contract.txt | python contract_agent.py
```

Model: `qwen/qwen3-coder:free` via OpenRouter.

## Run the web demo (presets only)

```bash
pip install flask
python app.py
```

Open http://localhost:5050 and pick one of the three example contracts.

## Project structure

```
contractguard/
app.py              # Flask server, returns preset example analyses
contract_agent.py   # Command-line agent, live LLM analysis
templates/
  index.html        # Web UI
```

## Status and limits

- Prototype. The web app analysis is preset only; the live model path exists only in the command-line tool.
- Output quality depends on the model and the contract text. It can miss or misread a clause.
- Not legal advice. Use it as a first pass, not a substitute for a lawyer.

## Roadmap

- [ ] Live AI analysis in the web app (replace presets with a real API call)
- [ ] PDF and DOCX upload
- [ ] Export the report as PDF
- [ ] Clause-level highlighting in the contract text
- [ ] More risk categories (IP ownership, jurisdiction, indemnification)
