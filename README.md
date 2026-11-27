# SME Trade Finance Assistant 🤖

An AI agent that turns a Saudi SME's trade data into a short, **bank-ready financing summary**.
Built with Python and Google Gemini using function calling (tool use).

## What it does
1. You ask: *"Prepare a bank-ready financing summary for company SME-001"*
2. The agent **decides by itself** which tools to call
3. It runs the tools on the company's invoice data
4. It writes a structured summary: Company Overview, Invoice Summary, Missing Information, Risks, Recommendation

## How the agent works
```
User question → Gemini decides: "Do I need a tool?"
                 ├─ Yes → run the tool → send result back → decide again
                 └─ No  → write the final answer
```
The agent loop is written by hand (no framework), so every step is visible and easy to follow.

## Tools
| Tool | What it does |
|------|-------------|
| `calculate_totals` | Total, paid and unpaid invoice amounts |
| `check_missing_fields` | Required company fields missing for a bank application (e.g. VAT number) |
| `flag_risks` | Late unpaid invoices and high dependence on one buyer |

## Design choices
- **No invented numbers:** the system prompt forces the agent to get every number from a tool.
- **Model fallback:** if one Gemini model is busy, the agent tries the next one.
- **Step limit:** the loop stops after 6 steps to avoid endless tool calls.
- **API key safety:** the key is read from a `.env` file that is never uploaded.

## Example output
```
🔧 Agent is using tool: calculate_totals {'company_id': 'SME-001'}
🔧 Agent is using tool: check_missing_fields {'company_id': 'SME-001'}
🔧 Agent is using tool: flag_risks {'company_id': 'SME-001'}

Risks:
1. Late Unpaid Invoice: INV-2 is unpaid and 45 days past due.
2. High Buyer Concentration: Panda Retail accounts for 91% of total sales.

Recommendation: Conditional Approval / Proceed with Caution.
```

## Run it
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then add your Gemini API key
python3 agent.py
```

## Note
All company data in `sme_data.json` is fictional sample data.