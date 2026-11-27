import json


def load_data(company_id):
    with open("sme_data.json") as f:
        data = json.load(f)
    return data.get(company_id)


def calculate_totals(company_id: str) -> dict:
    """Calculate total, paid and unpaid invoice amounts for a company."""
    company = load_data(company_id)
    if company is None:
        return {"error": "Company not found"}

    total = 0
    paid = 0
    unpaid = 0
    for inv in company["invoices"]:
        total = total + inv["amount"]
        if inv["status"] == "paid":
            paid = paid + inv["amount"]
        else:
            unpaid = unpaid + inv["amount"]

    return {"total": total, "paid": paid, "unpaid": unpaid,
            "number_of_invoices": len(company["invoices"])}


def check_missing_fields(company_id: str) -> dict:
    """Check which required company fields are missing for a bank application."""
    company = load_data(company_id)
    if company is None:
        return {"error": "Company not found"}

    required = ["company_name", "cr_number", "vat_number"]
    missing = []
    for field in required:
        if company.get(field, "") == "":
            missing.append(field)

    return {"missing_fields": missing}


def flag_risks(company_id: str) -> dict:
    """Find risks: late unpaid invoices and dependence on one buyer."""
    company = load_data(company_id)
    if company is None:
        return {"error": "Company not found"}

    risks = []
    buyer_totals = {}
    total = 0

    for inv in company["invoices"]:
        total = total + inv["amount"]
        buyer = inv["buyer"]
        buyer_totals[buyer] = buyer_totals.get(buyer, 0) + inv["amount"]
        if inv["status"] == "unpaid" and inv["days_late"] > 30:
            risks.append(inv["id"] + " is unpaid and " + str(inv["days_late"]) + " days late")

    for buyer in buyer_totals:
        share = buyer_totals[buyer] / total * 100
        if share > 50:
            risks.append(buyer + " is " + str(round(share)) + "% of sales (high dependence)")

    return {"risks": risks}