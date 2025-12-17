from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Dict, Any, List
import requests
import base64
import json
from dotenv import load_dotenv
load_dotenv()


from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# # Initialize Gemini LLM
# sales_llm = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
#     temperature=0.2,
#     max_output_tokens=500
# )

# Load system prompt
with open("sales_prompt.txt", "r", encoding="utf-8") as f:
    SALES_SYSTEM_PROMPT = f.read()


# ===================== STATE =====================

class LoanState(TypedDict):
    # Customer info
    customer_id: str
    conversation_history: List[Dict]
    user_message: str
    
    # Sales negotiation
    requested_amount: Optional[float]
    requested_tenure: Optional[int]
    negotiated_rate: Optional[float]
    application_ready: Optional[bool]
        # Sales flow control
    sales_stage: Optional[str]  # "DISCOVERY" | "NEGOTIATION" | "CONFIRMATION"

    
    # Offer & Pre-approval
    preapproved_limit: Optional[float]
    # Offer / Profile metadata
    customer_segment: Optional[str]

    
    # KYC
    kyc_ok: Optional[bool]
    kyc_ui: dict | None 
    kyc_data: Optional[Dict]
    
    # Credit & Underwriting
    credit_score: Optional[int]
    underwriting_result: Optional[str]
    approved_amount: Optional[float]
    
    # Documents
    salary_slip_file: Optional[bytes]
    salary_data: Optional[Dict]
    
    # Final output
    sanction_letter_url: Optional[str]
    
    # Error tracking
    error_message: Optional[str]

# ===================== AGENT NODES =====================

from pydantic import BaseModel
from langchain.agents.structured_output import ToolStrategy
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage



from pydantic import BaseModel
import json
from google import genai
import os

# ===================== MODEL =====================

class SalesDecision(BaseModel):
    amount: float | None = None
    tenure_months: int | None = None
    rate_expectation: str | None = None
    ready: bool = False




genai_client = genai.Client(
    api_key=os.environ["GOOGLE_API_KEY"]
)

# ===================== SALES AGENT =====================

def sales_agent(state: LoanState):

    user_msg = state["user_message"]
    history = state.get("conversation_history", [])
    stage = state.get("sales_stage", "DISCOVERY")
    turns = state.get("negotiation_turns", 0)


    # -------------------------------------------------
    # Build conversation context
    # -------------------------------------------------
    convo = ""
    for msg in history:
        convo += f"{msg['role'].upper()}: {msg['content']}\n"
    convo += f"USER: {user_msg}"

    # -------------------------------------------------
    # STEP A — Conversational response (NO JSON)
    # -------------------------------------------------
    SALES_CONVERSATION_PROMPT = f"""
You are a senior loan sales advisor.

Your goals:
- Understand why the customer needs the loan
- Help them choose a comfortable amount & tenure
- Set realistic expectations about interest rates
- Gently guide them toward proceeding

Behavior rules:
- Sound confident, calm, and helpful
- Ask ONE focused question at a time
- Suggest better options if something seems risky
- Never promise approval or exact rates
- If eligibility data is not available, say so clearly

Sales tactics you MAY use:
- EMI comfort framing
- Comparing shorter vs longer tenure
- Explaining rate vs eligibility trade-offs

Conversation so far:
{convo}

Respond like a human sales executive.
"""

    try:
        chat_response = genai_client.models.generate_content(
            model="gemini-2.5-pro",
            contents=SALES_CONVERSATION_PROMPT
        )
        assistant_reply = chat_response.text.strip()
    except Exception as e:
        return {
            "application_ready": False,
            "error_message": f"Sales conversation error: {str(e)}"
        }

    # -------------------------------------------------
    # STEP B — ALWAYS extract amount & tenure (cheap + safe)
    # -------------------------------------------------
    try:
        extract_prompt = f"""
Extract structured sales intent.

Return ONLY JSON:
{{
  "amount": number | null,
  "tenure_months": number | null,
  "rate_expectation": string | null
}}

Rules:
- Convert crore → rupees
- Convert years → months
- rate_expectation examples:
  - "lowest possible"
  - "market rate"
  - "flexible"
- If missing, return null

Conversation:
{convo}
"""
        resp = genai_client.models.generate_content(
            model="gemini-2.5-pro",
            contents=extract_prompt,
            config={"response_mime_type": "application/json"}
        )
        extracted = json.loads(resp.text)
    except Exception:
        extracted = {"amount": None, "tenure_months": None}

    # 🔒 LOCK values (state is source of truth)
    locked_amount = extracted.get("amount") or state.get("requested_amount")
    locked_tenure = extracted.get("tenure_months") or state.get("requested_tenure")

    # -------------------------------------------------
    # STEP C — Confirmation check (CODE decides)
    # -------------------------------------------------
    CONFIRM_PHRASES = [
        "yes proceed",
        "go ahead",
        "apply",
        "i want to apply",
        "confirm",
        "lets proceed",
        "let's proceed"
    ]

    user_confirmed = any(p in user_msg.lower() for p in CONFIRM_PHRASES)
         # ---------------- SALES STAGE TRANSITIONS ----------------

# ---------------- SALES STAGE TRANSITIONS ----------------

    if stage == "DISCOVERY" and locked_amount and locked_tenure:
     assistant_reply += (
        "\n\nJust to set expectations — a shorter tenure like this "
        "usually means higher monthly EMIs. "
        "Many customers prefer a slightly longer tenure for flexibility."
    )
     next_stage = "NEGOTIATION"

    elif stage == "NEGOTIATION":
     turns += 1

    # If user explicitly agrees → confirmation
     if user_confirmed:
        next_stage = "CONFIRMATION"

    # Force closure after 3 turns
     elif turns >= 3:
        assistant_reply += (
            "\n\nBased on what we’ve discussed, I can proceed with "
            "eligibility checks for this option. Shall I go ahead?"
        )
        next_stage = "CONFIRMATION"

    # Normal negotiation loop
     else:
        assistant_reply += (
            "\n\nWould you like to explore alternate tenures, "
            "or should I proceed with eligibility checks for this option?"
        )
        next_stage = "NEGOTIATION"

    elif stage == "CONFIRMATION":
     if not user_confirmed:
        assistant_reply += (
            "\n\nI can run an eligibility check and see what options fit you best. "
        "Shall I proceed?"
        )
     next_stage = "CONFIRMATION"

    else:
     next_stage = stage


    # -------------------------------------------------
    # STEP E — Update conversation history
    # -------------------------------------------------
    new_history = history + [
        {"role": "user", "content": user_msg},
        {"role": "assistant", "content": assistant_reply}
    ]

    # -------------------------------------------------
    # STEP F — Return updated state
    # -------------------------------------------------
    ready = (
    next_stage == "CONFIRMATION"
    and user_confirmed
    and locked_amount
    and locked_tenure
    )
    decision = SalesDecision(
    amount=locked_amount,
    tenure_months=locked_tenure,
    ready=ready
    )


    return {
        "requested_amount": decision.amount,
        "requested_tenure": decision.tenure_months,
        "application_ready": decision.ready,
        "conversation_history": new_history,
        "error_message": None,
        "sales_stage": next_stage,
        "negotiation_turns": turns  
    }


def offer_mart_lookup(state: LoanState):
    """Fetch pre-approved limit from Offer Mart"""
    cid = state["customer_id"]

    try:
        res = requests.get(
            f"http://localhost:8000/api/v1/offers/{cid}",
            timeout=5
        )
        res.raise_for_status()

        offers = res.json()

        # ---- SAFETY CHECKS ----
        if not isinstance(offers, list) or len(offers) == 0:
            return {
                "preapproved_limit": 0,
                "error_message": "No pre-approved offers available"
            }

        # Extract highest pre-approved amount


        best_offer = max(
        offers,
        key=lambda o: o.get("pre_approved_amount", 0)
        )

        return {
    "preapproved_limit": best_offer.get("pre_approved_amount", 0),
    "negotiated_rate": best_offer.get("interest_rate"),
    "customer_segment": best_offer.get("customer_segment"),
    "credit_score": best_offer.get("credit_score"),
    "error_message": None
        }



    except Exception as e:
        print(f"❌ Offer Mart error: {e}")
        return {
            "preapproved_limit": 0,
            "error_message": f"Offer Mart unavailable: {str(e)}"
        }


def kyc_agent(state: LoanState):
    """Fetch KYC status + customer profile from CRM"""

    cid = state["customer_id"]

    try:
        # -------------------------------------------------
        # 1️⃣ Fetch KYC STATUS (decision only)
        # -------------------------------------------------
        kyc_res = requests.get(
            f"http://localhost:8001/api/v1/customers/{cid}/kyc",
            timeout=5
        )
        kyc_res.raise_for_status()
        kyc_status = kyc_res.json()

        kyc_verified = kyc_status.get("kyc_status") == "verified"

        # -------------------------------------------------
        # 2️⃣ Fetch FULL CUSTOMER PROFILE (UI data)
        # -------------------------------------------------
        profile_res = requests.get(
            f"http://localhost:8001/api/v1/customers/{cid}",
            timeout=5
        )
        profile_res.raise_for_status()
        profile = profile_res.json()

        # -------------------------------------------------
        # 3️⃣ Build UI-SAFE SNAPSHOT
        # -------------------------------------------------
        def safe(v, default="N/A"):
            return v if v is not None else default

        emp = profile.get("employment", {})
        credit = profile.get("credit_profile", {})

        kyc_ui = {
            "full_name": safe(profile.get("full_name")),
            "age": safe(profile.get("age")),
            "gender": safe(profile.get("gender")),
            "segment": safe(profile.get("segment"), "unknown"),
            "customer_since": safe(profile.get("customer_since")),

            "employment": {
                "employer_name": safe(emp.get("employer_name")),
                "designation": safe(emp.get("designation")),
                "years_of_experience": safe(emp.get("years_of_experience")),
                "monthly_income": emp.get("monthly_income"),  # keep numeric
                "income_verified": bool(emp.get("income_verified")),
            },

            "credit": {
                "credit_score": safe(credit.get("credit_score")),
                "active_loans": safe(credit.get("active_loans")),
                "delinquencies": safe(credit.get("delinquencies")),
            }
        }

        return {
            "kyc_ok": kyc_verified,
            "kyc_data": kyc_status,   # raw KYC (internal)
            "kyc_ui": kyc_ui,         # 👈 UI uses ONLY this
            "error_message": None if kyc_verified else "KYC not verified"
        }

    except Exception as e:
        print(f"❌ KYC Agent Error: {e}")
        return {
            "kyc_ok": False,
            "kyc_ui": None,
            "error_message": f"KYC check failed: {str(e)}"
        }


def underwriting_agent(state: LoanState):
    """Evaluate creditworthiness and loan eligibility safely."""

    amount = state.get("requested_amount")
    cid = state.get("customer_id")
    pre_lim = state.get("preapproved_limit")

    # ---------------- VALIDATION CHECKS ----------------
    if amount is None:
        return {
            "underwriting_result": "rejected",
            "error_message": "Loan amount not provided by Sales Agent."
        }

    if pre_lim is None:
        return {
            "underwriting_result": "rejected",
            "error_message": "Pre-approved limit missing. Offer Mart lookup failed."
        }

    if amount <= 0:
        return {
            "underwriting_result": "rejected",
            "error_message": "Requested amount must be greater than zero."
        }

    # ---------------------------------------------------

    try:
        # Fetch credit score
        score_res = requests.get(
            f"http://localhost:8002/api/v1/credit-score/{cid}",
            timeout=5
        )
        score_res.raise_for_status()

        score_json = score_res.json()
        score = score_json.get("credit_score")

        # Safety check
        if score is None:
            return {
                "underwriting_result": "rejected",
                "error_message": "Credit score API returned incomplete data.",
            }

        # ---------------- UNDERWRITING RULES ----------------

        # Rule 1: Credit score minimum requirement
        if score < 650:
            return {
                "underwriting_result": "rejected",
                "credit_score": score,
                "error_message": f"Credit score too low ({score}). Minimum required is 650."
            }

        # Rule 2: Within pre-approved limit → instant approval
        if amount <= pre_lim:
            return {
                "underwriting_result": "approved",
                "credit_score": score,
                "approved_amount": amount,
                "error_message": None
            }


        # Rule 3: Up to 2× pre-approved → salary slip required
        if amount <= 2 * pre_lim:
         return {
        "underwriting_result": "needs_salary_slip",
        "credit_score": score,
        "error_message": (
            "Additional income verification required. "
            "Please upload your latest salary slip to continue."
        )
    }


        # Rule 4: Above 2× → reject
        return {
            "underwriting_result": "rejected",
            "credit_score": score,
            "error_message": "Requested amount exceeds 2× your pre-approved limit."
        }

    except Exception as e:
        print(f"❌ Underwriting error: {e}")
        return {
            "underwriting_result": "rejected",
            "error_message": f"Underwriting service failed: {str(e)}"
        }


def salary_slip_analyzer(state: LoanState):
    """Analyze uploaded salary slip image using Gemini 2.5 Flash directly (NO server)."""
    file_data = state.get("salary_slip_file")
    api_key = os.environ.get("GOOGLE_API_KEY")

    if not api_key:
        return {
            "salary_data": None,
            "error_message": "GENAI_API_KEY missing in environment variables"
        }

    if not file_data:
        return {
            "salary_data": None,
            "error_message": "No salary slip file provided"
        }

    try:
        # Convert bytes → base64
        b64 = base64.b64encode(file_data).decode("utf-8")

        client = genai.Client(api_key=api_key)

        # Call Gemini 2.5 Flash
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                {
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": b64,
                    }
                },
                {
                    "text": """
Extract only this JSON from the salary slip:

{
  "employee_name": "",
  "employer_name": "",
  "net_salary": 0,
  "gross_salary": 0,
  "basic_salary": 0,
  "hra": 0,
  "deductions": 0,
  "month": "",
  "year": ""
}

Rules:
- Values MUST be numbers (not strings)
- If missing, return null
- Do NOT guess
                    """
                }
            ],
            config={
                "response_mime_type": "application/json",
                "response_schema": {
                    "type": "object",
                    "properties": {
                        "employee_name": {"type": "string"},
                        "employer_name": {"type": "string"},
                        "net_salary": {"type": "number"},
                        "gross_salary": {"type": "number"},
                        "basic_salary": {"type": "number"},
                        "hra": {"type": "number"},
                        "deductions": {"type": "number"},
                        "month": {"type": "string"},
                        "year": {"type": "string"},
                    },
                }
            }
        )

        # LLM returns JSON string
        json_text = response.text

        try:
            parsed = json.loads(json_text)
        except json.JSONDecodeError:
            return {
                "salary_data": None,
                "error_message": f"Gemini returned invalid JSON: {json_text}"
            }

        return {
            "salary_data": parsed,
            "error_message": None
        }

    except Exception as e:
        return {
            "salary_data": None,
            "error_message": f"Gemini error: {str(e)}"
        }

def finalize_underwriting(state: LoanState):
    """Final EMI affordability check with full validation."""

    salary = state.get("salary_data")

    # ---------------- SAFE VALIDATION ----------------
    if not salary:
        return {
            "underwriting_result": "rejected",
            "error_message": "Salary data missing. Please upload salary slip."
        }

    net_salary = salary.get("net_salary")
    amount = state.get("requested_amount")
    rate = state.get("negotiated_rate")
    tenure = state.get("requested_tenure")

    # Validate extracted salary fields
    if net_salary is None or net_salary <= 0:
        return {
            "underwriting_result": "rejected",
            "error_message": "Net salary missing or invalid."
        }

    if amount is None or amount <= 0:
        return {
            "underwriting_result": "rejected",
            "error_message": "Loan amount invalid."
        }

    if rate is None or rate <= 0:
        return {
            "underwriting_result": "rejected",
            "error_message": "Interest rate invalid."
        }

    if tenure is None or tenure <= 0:
        return {
            "underwriting_result": "rejected",
            "error_message": "Tenure must be greater than zero."
        }

    # ---------------- SAFE EMI COMPUTATION ----------------
    try:
        r = rate / (12 * 100)

        # avoid division by zero
        denominator = (1 + r) ** tenure - 1
        if denominator == 0:
            return {
                "underwriting_result": "rejected",
                "error_message": "Invalid EMI calculation (check rate/tenure)."
            }

        emi = amount * r * ((1 + r) ** tenure) / denominator
        emi = round(emi, 2)

    except Exception as e:
        return {
            "underwriting_result": "rejected",
            "error_message": f"EMI computation error: {str(e)}"
        }

    # ---------------- DECISION RULE ----------------
    if emi <= 0.5 * net_salary:
        return {
            "underwriting_result": "approved",
            "approved_amount": amount,
            "error_message": None
        }

    return {
        "underwriting_result": "rejected",
        "error_message": (
            f"EMI ₹{emi:,.0f} exceeds 50% of net salary "
            f"(₹{net_salary:,.0f}). Not affordable."
        )
    }

from sanction_letter_generator import SanctionLetterGenerator
from datetime import datetime, timedelta

def sanction_letter_agent(state: LoanState):
    """Generate sanction letter PDF after approval"""

    # -------- SAFETY CHECKS --------
    if state.get("underwriting_result") != "approved":
        return {
            "error_message": "Loan not approved. Cannot generate sanction letter."
        }

    if not state.get("kyc_ok"):
        return {
            "error_message": "KYC not verified. Cannot generate sanction letter."
        }

    # -------- REQUIRED DATA --------
    amount = state.get("approved_amount")
    rate = state.get("negotiated_rate")
    tenure = state.get("requested_tenure")

    if not all([amount, rate, tenure]):
        return {
            "error_message": "Missing loan details for sanction letter."
        }

    # -------- PREPARE DATA --------
    generator = SanctionLetterGenerator(output_dir="generated_sanctions")

    loan_data = {
        "sanction_id": f"SANC{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "loan_type": "Home Loan",
        "sanctioned_amount": amount,
        "interest_rate": rate,
        "tenure_months": tenure,
        "processing_fee": 0,
        "processing_fee_waived": True,
        "first_emi_date": (datetime.now() + timedelta(days=30)).strftime("%d-%b-%Y"),
        "disbursement_date": (datetime.now() + timedelta(days=7)).strftime("%d-%b-%Y"),
        "late_payment_penalty": 500,
        "prepayment_charges": "2% of outstanding amount"
    }

    customer_data = {
        "customer_id": state["customer_id"],
        "full_name": "Customer Name",
        "first_name": "Customer",
        "address": "As per KYC",
        "mobile": "Registered Mobile",
        "email": "Registered Email"
    }

    # -------- GENERATE PDF --------
    pdf_path = generator.generate_sanction_letter(
        loan_data=loan_data,
        customer_data=customer_data
    )

    return {
        "sanction_letter_url": pdf_path,
        "error_message": None
    }


# ===================== ROUTING FUNCTIONS =====================

def sales_routing(state):
    if state.get("application_ready"):
        return "PROCEED"
    return "CONTINUE_CONVERSATION"



def kyc_routing(state: LoanState):
    """Check KYC status"""
    if state.get("kyc_ok", False):
        return "PROCEED"
    return "REJECTED"

def underwriting_routing(state: LoanState):
    """Route based on underwriting decision"""
    result = state.get("underwriting_result")
    
    if result == "approved":
        return "APPROVED"
    elif result == "needs_salary_slip":
        return "SALARY"
    else:
        return "REJECTED"

def salary_routing(state: LoanState):
    if state.get("salary_data"):
        return "FINAL"
    return "WAIT"

def final_check_routing(state: LoanState):
    """Route after salary slip analysis"""
    if state.get("underwriting_result") == "approved":
        return "SANCTION"
    return "REJECTED"

# ===================== GRAPH BUILDING =====================

graph = StateGraph(LoanState)

# Add nodes
graph.add_node("sales", sales_agent)
graph.add_node("offer_mart", offer_mart_lookup)
graph.add_node("kyc", kyc_agent)
graph.add_node("underwriting", underwriting_agent)
graph.add_node("salary_slip", salary_slip_analyzer)
graph.add_node("final_check", finalize_underwriting)
graph.add_node("sanction", sanction_letter_agent)
   
# Set entry point
graph.set_entry_point("sales")

# Sales agent routing (loop or proceed)
graph.add_conditional_edges(
    "sales",
    sales_routing,
    {
        "PROCEED": "offer_mart",
        "CONTINUE_CONVERSATION": END # Return to user for more conversation
    }
)

graph.add_edge("offer_mart", "kyc")

# KYC check with rejection path
graph.add_conditional_edges(
    "kyc",
    kyc_routing,
    {
        "PROCEED": "underwriting",
        "REJECTED": END
    }
)

# Underwriting decision routing
graph.add_conditional_edges(
    "underwriting",
    underwriting_routing,
    {
        "APPROVED": "sanction",
        "SALARY": "salary_slip",
        "REJECTED": END
    }
)


# Final check routing
graph.add_conditional_edges(
    "final_check",
    final_check_routing,
    {
        "SANCTION": "sanction",
        "REJECTED": END
    }
)
graph.add_conditional_edges(
    "salary_slip",
    salary_routing,
    {
        "FINAL": "final_check",
        "WAIT": END
    }
)


graph.add_edge("sanction", END)

# Compile workflow
loan_workflow = graph.compile()

print("✅ Loan Workflow Graph Ready with:")
print("   - Gemini LLM integration")
print("   - Conversation history tracking")
print("   - KYC rejection path")
print("   - Error handling on all API calls")
print("   - Proper state management")

# ===================== USAGE EXAMPLE =====================

if __name__ == "__main__":
    # Example: Run workflow
    initial_state = {
        "customer_id": "CUST001",
        "user_message": "I need a loan of 500000 for 36 months",
        "conversation_history": [],
        "sales_stage": "DISCOVERY",
        "requested_amount": None,
        "requested_tenure": None,
        "negotiated_rate": None,
        "application_ready": None,
        "preapproved_limit": None,
        "kyc_ok": None,
        "kyc_data": None,
        "kyc_ui": None,
        "credit_score": None,
        "underwriting_result": None,
        "approved_amount": None,
        "salary_slip_file": None,
        "salary_data": None,
        "sanction_letter_url": None,
        "error_message": None
    }
    
    try:
        result = loan_workflow.invoke(initial_state)
        
        print("\n" + "="*70)
        print("WORKFLOW RESULT")
        print("="*70)
        print(f"Underwriting: {result.get('underwriting_result')}")
        print(f"Approved Amount: {result.get('approved_amount')}")
        print(f"Sanction Letter: {result.get('sanction_letter_url')}")
        print(f"Error: {result.get('error_message')}")
        
    except Exception as e:
        print(f"❌ Workflow execution error: {e}")


