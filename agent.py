import warnings
warnings.filterwarnings("ignore")

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import calculate_totals, check_missing_fields, flag_risks, get_company_profile

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELS = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.7-flash"]

# The agent's tools: name -> function
TOOLS = {
    "get_company_profile": get_company_profile,
    "calculate_totals": calculate_totals,
    "check_missing_fields": check_missing_fields,
    "flag_risks": flag_risks,
}

SYSTEM_PROMPT = """You are a trade finance assistant for Saudi SMEs.
Your job is to prepare a short, bank-ready financing summary for a company.
Rules:
- Always use the tools to get numbers. Never invent numbers.
- Use every tool you need before writing the summary.
- The user may give a company ID (like SME-002) or a company name.
- If a tool returns "Company not found", tell the user and do not write a summary.
- You do not approve or reject financing. The bank decides.
- Final answer sections: Company Overview, Invoice Summary, Missing Information, Risks, Recommendation.
- Recommendation must be one of: Ready to apply, Needs more information, High risk. Then explain why in one or two lines.
- Be clear and short. Amounts are in SAR."""

config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    tools=[get_company_profile, calculate_totals, check_missing_fields, flag_risks],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


def ask_gemini(contents):
    for model in MODELS:
        try:
            return client.models.generate_content(model=model, contents=contents, config=config)
        except Exception as e:
            # Show the real error instead of "busy"
            print("  (" + model + " failed: " + str(e)[:200] + ")")
    raise Exception("All models failed. Try again in a few minutes.")


def run_agent(question):
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]

    for step in range(6):
        response = ask_gemini(contents)

        # No tool needed -> this is the final answer
        if not response.function_calls:
            return response.text

        # Keep what the model said (including its tool requests)
        contents.append(response.candidates[0].content)

        # Run each tool the model asked for
        results = []
        for call in response.function_calls:
            print("🔧 Agent is using tool:", call.name, call.args)
            tool = TOOLS[call.name]
            result = tool(**call.args)
            # Send the result back with the call id
            results.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response=result)))

        # Send the tool results back to the model
        contents.append(types.Content(role="user", parts=results))

    return "Stopped: too many steps."


if __name__ == "__main__":
    question = input("Ask the agent: ")
    print("\n" + run_agent(question))