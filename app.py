from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

PRESETS = {
    "gym": {
        "label": "Gym Membership Agreement",
        "contract": """GYM MEMBERSHIP AGREEMENT

This agreement is between FitLife Gyms Inc. ("Gym") and the Member.

1. MEMBERSHIP TERM & AUTO-RENEWAL
Your membership begins on the start date and continues month-to-month. UNLESS YOU PROVIDE WRITTEN CANCELLATION NOTICE AT LEAST 45 DAYS BEFORE YOUR BILLING DATE, your membership will automatically renew at the then-current rate, which may increase by up to 20% annually. Cancellation requests must be submitted in person at the front desk only.

2. FEES
Monthly dues are $79.99. An annual maintenance fee of $49 is charged each January. A $25 fee applies for each returned payment. Early cancellation within the first 12 months incurs a $200 termination fee. Locker rental is $15/month additional.

3. DATA SHARING
By signing, you consent to Gym sharing your data with fitness equipment partners and health analytics companies. Your workout data, body metrics, and visit frequency may be used for targeted advertising. Data is retained for 5 years post-cancellation.""",
        "analysis": {
            "auto_renewal": {
                "score": 8,
                "findings": [
                    {"quote": "UNLESS YOU PROVIDE WRITTEN CANCELLATION NOTICE AT LEAST 45 DAYS BEFORE YOUR BILLING DATE", "explanation": "45-day notice window is unusually long and easy to miss, locking you into another billing cycle automatically."},
                    {"quote": "which may increase by up to 20% annually", "explanation": "Prices can jump 20% every year on renewal with no further consent required from you."},
                    {"quote": "Cancellation requests must be submitted in person at the front desk only", "explanation": "In-person-only cancellation is a deliberate friction tactic to prevent members from leaving."}
                ]
            },
            "fees": {
                "score": 7,
                "findings": [
                    {"quote": "annual maintenance fee of $49 is charged each January", "explanation": "Hidden annual fee on top of monthly dues — not prominently disclosed upfront."},
                    {"quote": "Early cancellation within the first 12 months incurs a $200 termination fee", "explanation": "Steep exit penalty locks you in for a full year."}
                ]
            },
            "data_sharing": {
                "score": 6,
                "findings": [
                    {"quote": "sharing your data with fitness equipment partners and health analytics companies", "explanation": "Your health and workout data is shared broadly with third parties — sensitive information that could affect insurance rates."},
                    {"quote": "Data is retained for 5 years post-cancellation", "explanation": "Your data persists long after you leave, with no deletion option mentioned."}
                ]
            },
            "overall_score": 7,
            "summary": "High-risk membership agreement with aggressive auto-renewal traps, in-person-only cancellation, and broad health data sharing. Read the fine print before signing."
        }
    },
    "saas": {
        "label": "SaaS Software Agreement",
        "contract": """ENTERPRISE SOFTWARE SERVICE AGREEMENT

This agreement is between Nexus Platform Inc. ("Provider") and Customer.

1. TERM
Initial term is 24 months. Contract renews automatically for 12-month periods unless written notice is provided 90 days prior to term end.

2. FEES & PAYMENT
Annual fee is $12,000 billed upfront. Provider may adjust pricing at renewal with 30 days notice. Early termination fee equals 80% of remaining contract value. Overages above 10 user seats billed at $150/seat/month. Implementation fee of $2,500 is non-refundable.

3. DATA & PRIVACY
Customer data is processed and may be shared with sub-processors globally. Provider may use anonymized customer data to improve its products and train machine learning models. Data export is available at $500 per request. Post-termination data retention is 90 days, after which data is permanently deleted.""",
        "analysis": {
            "auto_renewal": {
                "score": 7,
                "findings": [
                    {"quote": "renews automatically for 12-month periods unless written notice is provided 90 days prior", "explanation": "A 90-day notice window is extreme — missing it by even one day locks you into another full year at $12,000."}
                ]
            },
            "fees": {
                "score": 9,
                "findings": [
                    {"quote": "Early termination fee equals 80% of remaining contract value", "explanation": "Exiting a 2-year, $24,000 contract early could cost you up to $19,200. This is one of the harshest ETF structures possible."},
                    {"quote": "Provider may adjust pricing at renewal with 30 days notice", "explanation": "Prices can change unilaterally with minimal notice, but you're already locked in by the 90-day cancellation window."},
                    {"quote": "Data export is available at $500 per request", "explanation": "Charging to access your own data is a vendor lock-in tactic — switching providers gets expensive fast."}
                ]
            },
            "data_sharing": {
                "score": 6,
                "findings": [
                    {"quote": "may use anonymized customer data to improve its products and train machine learning models", "explanation": "Your business data trains their AI — 'anonymized' offers limited protection for proprietary workflows."},
                    {"quote": "shared with sub-processors globally", "explanation": "Data crosses international borders to unspecified third parties, creating compliance risk under GDPR or CCPA."}
                ]
            },
            "overall_score": 8,
            "summary": "Critical financial risk from the 80% early termination fee combined with an aggressive 90-day auto-renewal window. Negotiate the ETF and notice period before signing."
        }
    },
    "mobile": {
        "label": "Mobile App Terms of Service",
        "contract": """MOBILE APPLICATION TERMS OF SERVICE

These terms govern your use of the QuickTrack app operated by DataPulse Corp.

1. SUBSCRIPTION & RENEWAL
Premium subscription is $9.99/month. Subscription renews automatically each month. You may cancel at any time; cancellation takes effect at end of current billing period.

2. FEES
No early termination fees. Refunds are not provided for partial months. In-app purchases are final.

3. DATA COLLECTION & USE
We collect your location data (continuous), contacts, browsing history within the app, purchase behavior, and device identifiers. This data is shared with over 200 advertising partners. We sell individual-level (not just aggregated) user data to data brokers. You consent to receiving targeted ads based on your full behavioral profile. We may share data with law enforcement without notice. Data is retained indefinitely. There is no option to delete your account data.""",
        "analysis": {
            "auto_renewal": {
                "score": 2,
                "findings": [
                    {"quote": "Subscription renews automatically each month. You may cancel at any time", "explanation": "Standard monthly auto-renewal with easy cancellation — low risk."}
                ]
            },
            "fees": {
                "score": 2,
                "findings": [
                    {"quote": "No early termination fees. Refunds are not provided for partial months.", "explanation": "No ETF is good. No pro-rated refunds is standard and low risk."}
                ]
            },
            "data_sharing": {
                "score": 10,
                "findings": [
                    {"quote": "shared with over 200 advertising partners", "explanation": "Your data goes to hundreds of third parties — you have no visibility into who they are or what they do with it."},
                    {"quote": "We sell individual-level (not just aggregated) user data to data brokers", "explanation": "This is the most aggressive form of data monetization. Your personal profile is a product being sold."},
                    {"quote": "We may share data with law enforcement without notice", "explanation": "No warrant canary, no notification — law enforcement gets your data silently."},
                    {"quote": "Data is retained indefinitely. There is no option to delete your account data.", "explanation": "You can never erase your data — a direct violation of GDPR right-to-erasure and CCPA deletion rights."},
                    {"quote": "collect your location data (continuous), contacts, browsing history", "explanation": "Continuous location tracking plus contacts and browsing history is an extremely invasive data collection scope."}
                ]
            },
            "overall_score": 8,
            "summary": "Low financial risk but catastrophic privacy risk — this app sells your individual data to brokers, tracks you continuously, and retains your data forever with no deletion option."
        }
    }
}


@app.route("/")
def index():
    presets = {k: v["label"] for k, v in PRESETS.items()}
    return render_template("index.html", presets=presets)


@app.route("/analyze", methods=["POST"])
def analyze():
    preset_id = request.json.get("preset")
    if preset_id not in PRESETS:
        return jsonify({"error": "Unknown preset"}), 400
    p = PRESETS[preset_id]
    return jsonify({"contract": p["contract"], "analysis": p["analysis"]})


if __name__ == "__main__":
    app.run(debug=True, port=5050)
