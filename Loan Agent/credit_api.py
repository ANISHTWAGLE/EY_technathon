"""
T.A.R.A.N.G. Credit Bureau Mock API
Provides simulated credit bureau reports, scores, and inquiries
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum
import random

app = FastAPI(
    title="T.A.R.A.N.G. Credit Bureau API",
    description="Mock API to fetch credit scores and bureau reports",
    version="1.0.0"
)

# CORS for frontend or other microservices
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ================= ENUMS =================

class BureauName(str, Enum):
    CIBIL = "CIBIL"
    EXPERIAN = "EXPERIAN"
    EQUIFAX = "EQUIFAX"
    CRIF = "CRIF"

class RiskGrade(str, Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    VERY_POOR = "very_poor"

# ================= MODELS =================

class CreditInquiry(BaseModel):
    date: str
    lender_name: str
    loan_type: str
    amount_requested: float
    hard_inquiry: bool

class CreditAccount(BaseModel):
    account_id: str
    type: str  # credit_card, personal_loan, vehicle_loan, home_loan
    sanctioned_amount: float
    outstanding_amount: float
    status: str  # active, closed, written_off
    repayment_track: str  # excellent, good, fair, poor

class CreditReport(BaseModel):
    customer_id: str
    bureau: BureauName
    credit_score: int
    risk_grade: RiskGrade
    last_updated: str
    total_accounts: int
    active_accounts: int
    closed_accounts: int
    delinquencies: int
    utilization_percentage: float
    credit_inquiries: List[CreditInquiry]
    accounts: List[CreditAccount]

# ================= MOCK DATABASE =================

def random_score():
    """Generate semi-realistic credit score."""
    return random.randint(580, 850)

def calculate_risk_grade(score: int) -> RiskGrade:
    if score >= 750: return RiskGrade.EXCELLENT
    if score >= 700: return RiskGrade.GOOD
    if score >= 650: return RiskGrade.FAIR
    if score >= 600: return RiskGrade.POOR
    return RiskGrade.VERY_POOR

# Mock bureau data
MOCK_BUREAU_DATA: Dict[str, Dict] = {
    "CUST001": {
        "score": 780,
        "delinquencies": 0,
        "utilization": 28.4,
        "inquiries": 2
    },
    "CUST002": {
        "score": 720,
        "delinquencies": 0,
        "utilization": 35.0,
        "inquiries": 1
    },
    "CUST003": {
        "score": 680,
        "delinquencies": 1,
        "utilization": 47.5,
        "inquiries": 3
    },
    "CUST004": {
        "score": 815,
        "delinquencies": 0,
        "utilization": 19.0,
        "inquiries": 1
    }
}

MOCK_LENDERS = ["HDFC Bank", "ICICI Bank", "Axis Bank", "SBI", "Bajaj Finance"]
MOCK_LOAN_TYPES = ["Personal Loan", "Credit Card", "Vehicle Loan", "Home Loan"]

# ================= HELPER FUNCTIONS =================

def generate_inquiries(count: int) -> List[CreditInquiry]:
    inquiries = []
    for _ in range(count):
        inquiries.append(
            CreditInquiry(
                date=datetime.now().strftime("%Y-%m-%d"),
                lender_name=random.choice(MOCK_LENDERS),
                loan_type=random.choice(MOCK_LOAN_TYPES),
                amount_requested=random.choice([50000, 100000, 300000, 800000]),
                hard_inquiry=random.choice([True, False])
            )
        )
    return inquiries

def generate_accounts(score: int) -> List[CreditAccount]:
    accounts = []
    n = random.randint(2, 6)
    for i in range(n):
        status = random.choice(["active", "closed"])
        repayment = (
            "excellent" if score >= 750 else
            "good" if score >= 700 else
            "fair" if score >= 650 else
            "poor"
        )

        accounts.append(
            CreditAccount(
                account_id=f"ACC{random.randint(10000,99999)}",
                type=random.choice(["credit_card", "personal_loan", "vehicle_loan"]),
                sanctioned_amount=random.randint(50000, 500000),
                outstanding_amount=random.randint(0, 300000),
                status=status,
                repayment_track=repayment
            )
        )
    return accounts

# ================= API ENDPOINTS =================

@app.get("/")
def health_check():
    return {
        "service": "T.A.R.A.N.G. Credit Bureau API",
        "status": "running",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/credit-score/{customer_id}")
def get_credit_score(customer_id: str, bureau: BureauName = BureauName.CIBIL):
    """Return only credit score (simple lookup)."""

    if customer_id not in MOCK_BUREAU_DATA:
        # generate fresh random mock score
        score = random_score()
        MOCK_BUREAU_DATA[customer_id] = {
            "score": score,
            "delinquencies": random.randint(0, 2),
            "utilization": round(random.uniform(20, 60), 1),
            "inquiries": random.randint(1, 4)
        }

    data = MOCK_BUREAU_DATA[customer_id]

    return {
        "customer_id": customer_id,
        "bureau": bureau,
        "credit_score": data["score"],
        "risk_grade": calculate_risk_grade(data["score"]),
        "last_updated": datetime.now().isoformat()
    }

@app.get("/api/v1/credit-report/{customer_id}", response_model=CreditReport)
def get_credit_report(customer_id: str, bureau: BureauName = BureauName.CIBIL):
    """Return full mock credit bureau report."""

    if customer_id not in MOCK_BUREAU_DATA:
        raise HTTPException(status_code=404, detail="Customer not found in bureau records")

    data = MOCK_BUREAU_DATA[customer_id]
    score = data["score"]

    report = CreditReport(
        customer_id=customer_id,
        bureau=bureau,
        credit_score=score,
        risk_grade=calculate_risk_grade(score),
        last_updated=datetime.now().isoformat(),
        total_accounts=random.randint(2, 6),
        active_accounts=random.randint(1, 3),
        closed_accounts=random.randint(0, 3),
        delinquencies=data["delinquencies"],
        utilization_percentage=data["utilization"],
        credit_inquiries=generate_inquiries(data["inquiries"]),
        accounts=generate_accounts(score)
    )

    return report

@app.get("/api/v1/credit-bureau/search")
def search_bureau(query: str = Query(..., min_length=3)):
    """Search customers in bureau database."""

    results = [cid for cid in MOCK_BUREAU_DATA.keys() if query.lower() in cid.lower()]

    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }

# ================= RUN SERVER =================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting T.A.R.A.N.G. Credit Bureau API...")
    print("📌 Docs: http://localhost:8002/docs")
    uvicorn.run(app, host="0.0.0.0", port=8002)
