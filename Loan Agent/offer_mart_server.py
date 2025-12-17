from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import json
import random
from enum import Enum

app = FastAPI(
    title="T.A.R.A.N.G. Offer Mart API",
    description="Mock API for pre-approved loan offers",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ MODELS ============

class OfferStatus(str, Enum):
    ACTIVE = "active"
    PENDING = "pending"
    EXPIRED = "expired"
    CLAIMED = "claimed"

class LoanType(str, Enum):
    PERSONAL = "personal_loan"
    HOME = "home_loan"
    BUSINESS = "business_loan"
    VEHICLE = "vehicle_loan_car"
    TWO_WHEELER = "vehicle_loan_two_wheeler"
    EDUCATION_DOMESTIC = "education_loan_domestic"
    EDUCATION_INTL = "education_loan_international"
    GOLD = "gold_loan"
    PROPERTY = "property_loan"
    MSME = "msme_loan"

class CustomerSegment(str, Enum):
    PREMIUM = "premium"
    STANDARD = "standard"
    NEW = "new"

class PreApprovedOffer(BaseModel):
    offer_id: str
    customer_id: str
    customer_name: str
    loan_type: LoanType
    product_name: str
    pre_approved_amount: float
    min_amount: float
    max_amount: float
    interest_rate: float
    tenure_months: int
    emi_amount: float
    processing_fee: float
    processing_fee_waived: bool
    special_benefits: List[str]
    offer_valid_until: str
    credit_score: int
    customer_segment: CustomerSegment
    status: OfferStatus
    created_at: str
    terms_conditions: List[str]

class CustomerRequest(BaseModel):
    customer_id: str
    phone: Optional[str] = None
    email: Optional[str] = None

class OfferAcceptance(BaseModel):
    offer_id: str
    customer_id: str
    accepted_amount: float
    accepted_tenure_months: int

# ============ MOCK DATA ============

# Load loan plans from JSON
with open('loan_types.json', 'r') as f:
    LOAN_PLANS = json.load(f)

# Mock customer database
MOCK_CUSTOMERS = {
    "CUST001": {
        "name": "Rajesh Kumar",
        "phone": "+919876543210",
        "email": "rajesh.kumar@email.com",
        "credit_score": 780,
        "segment": "premium",
        "annual_income": 1200000,
        "existing_customer": True
    },
    "CUST002": {
        "name": "Priya Sharma",
        "phone": "+919876543211",
        "email": "priya.sharma@email.com",
        "credit_score": 720,
        "segment": "standard",
        "annual_income": 800000,
        "existing_customer": True
    },
    "CUST003": {
        "name": "Amit Patel",
        "phone": "+919876543212",
        "email": "amit.patel@email.com",
        "credit_score": 650,
        "segment": "new",
        "annual_income": 500000,
        "existing_customer": False
    },
    "CUST004": {
        "name": "Sneha Reddy",
        "phone": "+919876543213",
        "email": "sneha.reddy@email.com",
        "credit_score": 800,
        "segment": "premium",
        "annual_income": 1500000,
        "existing_customer": True
    }
}

# In-memory offer storage
OFFERS_DB = {}

# ============ HELPER FUNCTIONS ============

def calculate_emi(principal: float, rate: float, tenure_months: int) -> float:
    """Calculate EMI using standard formula"""
    monthly_rate = rate / (12 * 100)
    emi = principal * monthly_rate * ((1 + monthly_rate) ** tenure_months) / \
          (((1 + monthly_rate) ** tenure_months) - 1)
    return round(emi, 2)

def generate_offer_id() -> str:
    """Generate unique offer ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_num = random.randint(1000, 9999)
    return f"OFR{timestamp}{random_num}"

def get_adjusted_rate(base_rate: float, credit_score: int, segment: str) -> float:
    """Calculate adjusted interest rate based on customer profile"""
    rate = base_rate
    
    # Credit score adjustment
    if credit_score >= 750:
        rate -= 0.5
    elif credit_score >= 700:
        rate += 0.0
    elif credit_score >= 650:
        rate += 1.0
    else:
        rate += 2.0
    
    # Segment adjustment
    if segment == "premium":
        rate -= 0.5
    elif segment == "new":
        rate += 0.5
    
    return round(rate, 2)

def create_pre_approved_offer(customer_id: str, loan_type: str) -> PreApprovedOffer:
    """Generate a pre-approved offer for a customer"""
    customer = MOCK_CUSTOMERS.get(customer_id)
    if not customer:
        raise ValueError("Customer not found")
    
    # Get loan product details
    product = LOAN_PLANS["products"][loan_type]
    
    # Calculate pre-approved amount (based on income)
    income_multiplier = {
        "premium": 30,
        "standard": 20,
        "new": 10
    }
    multiplier = income_multiplier[customer["segment"]]
    pre_approved_amt = min(
        customer["annual_income"] * multiplier / 12,
        product["amount_range"]["max"]
    )
    pre_approved_amt = round(pre_approved_amt, -3)  # Round to nearest 1000
    
    # Get adjusted interest rate
    base_rate = product["interest_rate"]["base_rate"]
    adjusted_rate = get_adjusted_rate(base_rate, customer["credit_score"], customer["segment"])
    
    # Default tenure
    tenure = 36  # 3 years default
    if loan_type == "home_loan":
        tenure = 240
    elif loan_type == "business_loan":
        tenure = 60
    
    # Calculate EMI
    emi = calculate_emi(pre_approved_amt, adjusted_rate, tenure)
    
    # Processing fee
    processing_fee = 0
    fee_waived = False
    if customer["segment"] == "premium" or customer["existing_customer"]:
        fee_waived = True
    else:
        if product["processing_fee"]["type"] == "fixed":
            processing_fee = product["processing_fee"]["amount"]
        else:
            processing_fee = pre_approved_amt * product["processing_fee"]["rate"] / 100
    
    # Special benefits
    benefits = product["features"][:3]
    if customer["segment"] == "premium":
        benefits.append("Dedicated Relationship Manager")
        benefits.append("Priority Processing")
    if fee_waived:
        benefits.append("Zero Processing Fee")
    
    # Offer validity
    valid_until = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    
    offer = PreApprovedOffer(
        offer_id=generate_offer_id(),
        customer_id=customer_id,
        customer_name=customer["name"],
        loan_type=loan_type,
        product_name=product["name"],
        pre_approved_amount=pre_approved_amt,
        min_amount=product["amount_range"]["min"],
        max_amount=min(pre_approved_amt * 1.2, product["amount_range"]["max"]),
        interest_rate=adjusted_rate,
        tenure_months=tenure,
        emi_amount=emi,
        processing_fee=processing_fee,
        processing_fee_waived=fee_waived,
        special_benefits=benefits,
        offer_valid_until=valid_until,
        credit_score=customer["credit_score"],
        customer_segment=customer["segment"],
        status=OfferStatus.ACTIVE,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        terms_conditions=[
            "Offer subject to final documentation and verification",
            "Interest rate may vary based on final credit assessment",
            "Processing fee applicable as per policy",
            "Prepayment charges as per loan agreement",
            "Subject to KYC compliance"
        ]
    )
    
    return offer

# ============ API ENDPOINTS ============

@app.get("/")
def root():
    """API health check"""
    return {
        "service": "T.A.R.A.N.G. Offer Mart API",
        "status": "running",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/offers/{customer_id}", response_model=List[PreApprovedOffer])
def get_customer_offers(
    customer_id: str,
    status: Optional[OfferStatus] = None,
    loan_type: Optional[LoanType] = None
):
    """
    Get all pre-approved offers for a customer
    
    - **customer_id**: Customer unique identifier
    - **status**: Filter by offer status (optional)
    - **loan_type**: Filter by loan type (optional)
    """
    if customer_id not in MOCK_CUSTOMERS:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Check if offers exist for this customer
    customer_offers = [
        offer for offer in OFFERS_DB.values() 
        if offer.customer_id == customer_id
    ]
    
    # Generate offers if none exist
    if not customer_offers:
        customer = MOCK_CUSTOMERS[customer_id]
        segment = customer["segment"]
        
        # Generate offers based on customer segment
        offer_types = []
        if segment == "premium":
            offer_types = ["personal_loan", "home_loan", "vehicle_loan_car"]
        elif segment == "standard":
            offer_types = ["personal_loan", "business_loan"]
        else:
            offer_types = ["personal_loan"]
        
        for lt in offer_types:
            offer = create_pre_approved_offer(customer_id, lt)
            OFFERS_DB[offer.offer_id] = offer
            customer_offers.append(offer)
    
    # Apply filters
    if status:
        customer_offers = [o for o in customer_offers if o.status == status]
    if loan_type:
        customer_offers = [o for o in customer_offers if o.loan_type == loan_type]
    
    return customer_offers

@app.get("/api/v1/offers/by-id/{offer_id}", response_model=PreApprovedOffer)
def get_offer_by_id(offer_id: str):
    """
    Get specific offer by offer ID
    
    - **offer_id**: Unique offer identifier
    """
    if offer_id not in OFFERS_DB:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    return OFFERS_DB[offer_id]

@app.post("/api/v1/offers/generate", response_model=PreApprovedOffer)
def generate_new_offer(customer_id: str, loan_type: LoanType):
    """
    Generate a new pre-approved offer for a customer
    
    - **customer_id**: Customer unique identifier
    - **loan_type**: Type of loan product
    """
    if customer_id not in MOCK_CUSTOMERS:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    try:
        offer = create_pre_approved_offer(customer_id, loan_type)
        OFFERS_DB[offer.offer_id] = offer
        return offer
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/offers/accept")
def accept_offer(acceptance: OfferAcceptance):
    """
    Accept a pre-approved offer
    
    - **offer_id**: Offer to accept
    - **customer_id**: Customer accepting the offer
    - **accepted_amount**: Final loan amount requested
    - **accepted_tenure_months**: Final tenure selected
    """
    if acceptance.offer_id not in OFFERS_DB:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    offer = OFFERS_DB[acceptance.offer_id]
    
    # Validate customer
    if offer.customer_id != acceptance.customer_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    # Validate amount
    if not (offer.min_amount <= acceptance.accepted_amount <= offer.max_amount):
        raise HTTPException(
            status_code=400, 
            detail=f"Amount must be between {offer.min_amount} and {offer.max_amount}"
        )
    
    # Update offer status
    offer.status = OfferStatus.CLAIMED
    
    # Recalculate EMI with accepted terms
    new_emi = calculate_emi(
        acceptance.accepted_amount,
        offer.interest_rate,
        acceptance.accepted_tenure_months
    )
    
    return {
        "message": "Offer accepted successfully",
        "offer_id": offer.offer_id,
        "status": "claimed",
        "accepted_amount": acceptance.accepted_amount,
        "accepted_tenure": acceptance.accepted_tenure_months,
        "final_emi": new_emi,
        "next_steps": [
            "Document verification initiated",
            "Underwriting agent will review your application",
            "Upload required documents via portal",
            "Approval decision within 24-48 hours"
        ]
    }

@app.get("/api/v1/customers/{customer_id}/eligibility")
def check_eligibility(customer_id: str):
    """
    Check customer eligibility for various loan products
    
    - **customer_id**: Customer unique identifier
    """
    if customer_id not in MOCK_CUSTOMERS:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    customer = MOCK_CUSTOMERS[customer_id]
    eligibility = {}
    
    for loan_type, product in LOAN_PLANS["products"].items():
        eligible = True
        reasons = []
        
        # Check credit score
        if "min_credit_score" in product["eligibility"]:
            if customer["credit_score"] < product["eligibility"]["min_credit_score"]:
                eligible = False
                reasons.append(f"Credit score below minimum ({product['eligibility']['min_credit_score']})")
        
        # Check income
        if "min_income" in product["eligibility"]:
            monthly_income = customer["annual_income"] / 12
            if monthly_income < product["eligibility"]["min_income"]:
                eligible = False
                reasons.append(f"Income below minimum (₹{product['eligibility']['min_income']})")
        
        eligibility[loan_type] = {
            "product_name": product["name"],
            "eligible": eligible,
            "reasons": reasons if not eligible else ["All eligibility criteria met"],
            "max_eligible_amount": customer["annual_income"] * 20 / 12 if eligible else 0
        }
    
    return {
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "credit_score": customer["credit_score"],
        "eligibility": eligibility
    }

@app.get("/api/v1/promotions/active")
def get_active_promotions():
    """Get all active promotional campaigns"""
    promotions = LOAN_PLANS.get("promotions", {})
    if promotions.get("active"):
        return promotions.get("campaigns", [])
    return []

@app.post("/api/v1/offers/bulk-generate")
def bulk_generate_offers(customer_ids: List[str]):
    """
    Bulk generate offers for multiple customers
    
    - **customer_ids**: List of customer identifiers
    """
    results = []
    
    for cid in customer_ids:
        if cid not in MOCK_CUSTOMERS:
            results.append({
                "customer_id": cid,
                "status": "failed",
                "reason": "Customer not found"
            })
            continue
        
        try:
            # Generate 2-3 offers per customer
            customer = MOCK_CUSTOMERS[cid]
            offer_types = ["personal_loan"]
            
            if customer["segment"] == "premium":
                offer_types.extend(["home_loan", "vehicle_loan_car"])
            
            generated_offers = []
            for lt in offer_types:
                offer = create_pre_approved_offer(cid, lt)
                OFFERS_DB[offer.offer_id] = offer
                generated_offers.append(offer.offer_id)
            
            results.append({
                "customer_id": cid,
                "status": "success",
                "offers_generated": len(generated_offers),
                "offer_ids": generated_offers
            })
        except Exception as e:
            results.append({
                "customer_id": cid,
                "status": "failed",
                "reason": str(e)
            })
    
    return {
        "total_processed": len(customer_ids),
        "successful": len([r for r in results if r["status"] == "success"]),
        "failed": len([r for r in results if r["status"] == "failed"]),
        "results": results
    }

# ============ RUN SERVER ============

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting T.A.R.A.N.G. Offer Mart API Server...")
    print("📝 API Documentation: http://localhost:8000/docs")
    print("🔍 Alternative docs: http://localhost:8000/redoc")
    uvicorn.run(app, host="0.0.0.0", port=8000)