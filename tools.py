import json


def load_data(company_id):
    with open("sme_data.json") as f:
        data = json.load(f)

    # Search by ID (like SME-002)
    if company_id in data:
        return data[company_id]

    # Search by name (like Al Noor Trading)
    for key in data:
        if data[key]["company_name"].lower() == company_id.strip().lower():
            return data[key]

    return None


def get_company_profile(company_id: str) -> dict:
    """Get basic company info: name, CR number, VAT number and years in business.
    company_id can be the ID (like SME-002) or the company name."""
    company = load_data(company_id)
    if company is None:
        return {"error": "Company not found"}

    return {"company_name": company["company_name"],
            "cr_number": company["cr_number"],
            "vat_number": company["vat_number"],
            "years_in_business": company["years_in_business"]}


def calculate_totals(company_id: str) -> dict:
    """Calculate total, paid and unpaid invoice amounts for a company.
    company_id can be the ID (like SME-002) or the company name."""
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
    """Check which required company fields are missing for a bank application.
    company_id can be the ID (like SME-002) or the company name."""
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
    """Find risks: no invoices, new company, late unpaid invoices and dependence on one buyer.
    company_id can be the ID (like SME-002) or the company name."""
    company = load_data(company_id)
    if company is None:
        return {"error": "Company not found"}

    risks = []

    if len(company["invoices"]) == 0:
        risks.append("No invoice history, the bank cannot assess payment behavior")

    if company["years_in_business"] < 2:
        risks.append("New company, only " + str(company["years_in_business"]) + " year(s) in business")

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