"""
T.A.R.A.N.G. CRM Server with KYC Data
Provides customer information, KYC status, and verification services
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum
import random

app = FastAPI(
    title="T.A.R.A.N.G. CRM & KYC API",
    description="Customer Relationship Management with KYC verification",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ ENUMS ============

class KYCStatus(str, Enum):
    VERIFIED = "verified"
    PENDING = "pending"
    REJECTED = "rejected"
    EXPIRED = "expired"
    NOT_STARTED = "not_started"

class EmploymentType(str, Enum):
    SALARIED = "salaried"
    SELF_EMPLOYED = "self_employed"
    BUSINESS = "business"
    PROFESSIONAL = "professional"
    RETIRED = "retired"
    UNEMPLOYED = "unemployed"

class AccountStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    DORMANT = "dormant"

class DocumentType(str, Enum):
    PAN_CARD = "pan_card"
    AADHAAR_CARD = "aadhaar_card"
    PASSPORT = "passport"
    DRIVING_LICENSE = "driving_license"
    VOTER_ID = "voter_id"
    SALARY_SLIP = "salary_slip"
    BANK_STATEMENT = "bank_statement"
    ITR = "itr"
    BUSINESS_PROOF = "business_proof"
    ADDRESS_PROOF = "address_proof"

# ============ MODELS ============

class Address(BaseModel):
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    state: str
    pincode: str
    country: str = "India"
    address_type: str = "residential"

class Document(BaseModel):
    document_type: DocumentType
    document_number: str
    document_url: Optional[str] = None
    verified: bool
    verified_date: Optional[str] = None
    expiry_date: Optional[str] = None
    issued_date: Optional[str] = None

class EmploymentDetails(BaseModel):
    employment_type: EmploymentType
    employer_name: Optional[str] = None
    designation: Optional[str] = None
    years_of_experience: Optional[int] = None
    monthly_income: float
    annual_income: float
    income_verified: bool = False
    business_vintage_months: Optional[int] = None

class BankAccount(BaseModel):
    account_number: str
    bank_name: str
    ifsc_code: str
    account_type: str
    branch: str
    primary: bool = False

class CreditProfile(BaseModel):
    credit_score: int
    credit_bureau: str = "CIBIL"
    last_updated: str
    total_accounts: int
    active_loans: int
    credit_utilization: float
    payment_history: str
    delinquencies: int
    recent_inquiries: int

class LoanHistory(BaseModel):
    loan_id: str
    loan_type: str
    loan_amount: float
    disbursed_date: str
    status: str
    emi_amount: float
    outstanding_amount: float
    repayment_track: str

class Customer(BaseModel):
    customer_id: str
    first_name: str
    middle_name: Optional[str] = None
    last_name: str
    full_name: str
    date_of_birth: str
    age: int
    gender: str
    mobile: str
    email: EmailStr
    pan_number: str
    aadhaar_number: str
    kyc_status: KYCStatus
    kyc_verified_date: Optional[str] = None
    account_status: AccountStatus
    customer_since: str
    segment: str
    addresses: List[Address]
    documents: List[Document]
    employment: EmploymentDetails
    bank_accounts: List[BankAccount]
    credit_profile: CreditProfile
    loan_history: List[LoanHistory]
    relationship_manager: Optional[str] = None
    preferred_language: str = "English"
    marital_status: str
    dependents: int
    existing_customer: bool
    cibil_consent: bool = True
    last_updated: str

class KYCVerificationRequest(BaseModel):
    customer_id: str
    documents_to_verify: List[DocumentType]
    verifier_id: str

class KYCVerificationResponse(BaseModel):
    customer_id: str
    verification_id: str
    status: str
    verified_documents: List[DocumentType]
    failed_documents: List[Dict]
    timestamp: str

# ============ MOCK CRM DATABASE ============

CRM_DATABASE = {
    "CUST001": {
        "customer_id": "CUST001",
        "first_name": "Rajesh",
        "middle_name": "Kumar",
        "last_name": "Sharma",
        "full_name": "Rajesh Kumar Sharma",
        "date_of_birth": "1985-03-15",
        "age": 39,
        "gender": "Male",
        "mobile": "+919876543210",
        "email": "rajesh.sharma@email.com",
        "pan_number": "ABCDE1234F",
        "aadhaar_number": "1234-5678-9012",
        "kyc_status": "verified",
        "kyc_verified_date": "2023-08-15",
        "account_status": "active",
        "customer_since": "2020-01-15",
        "segment": "premium",
        "addresses": [
            {
                "address_line1": "A-304, Silver Oak Apartments",
                "address_line2": "Sector 21, Nerul",
                "city": "Navi Mumbai",
                "state": "Maharashtra",
                "pincode": "400706",
                "country": "India",
                "address_type": "residential"
            },
            {
                "address_line1": "Tech Park Building, 5th Floor",
                "address_line2": "BKC, Bandra East",
                "city": "Mumbai",
                "state": "Maharashtra",
                "pincode": "400051",
                "country": "India",
                "address_type": "office"
            }
        ],
        "documents": [
            {
                "document_type": "pan_card",
                "document_number": "ABCDE1234F",
                "verified": True,
                "verified_date": "2023-08-15",
                "issued_date": "2015-05-10"
            },
            {
                "document_type": "aadhaar_card",
                "document_number": "1234-5678-9012",
                "verified": True,
                "verified_date": "2023-08-15"
            },
            {
                "document_type": "salary_slip",
                "document_number": "SS-2024-11",
                "verified": True,
                "verified_date": "2024-11-05"
            },
            {
                "document_type": "bank_statement",
                "document_number": "HDFC-ACC-12345",
                "verified": True,
                "verified_date": "2024-11-01"
            }
        ],
        "employment": {
            "employment_type": "salaried",
            "employer_name": "TCS Limited",
            "designation": "Senior Software Engineer",
            "years_of_experience": 12,
            "monthly_income": 125000,
            "annual_income": 1500000,
            "income_verified": True
        },
        "bank_accounts": [
            {
                "account_number": "12345678901234",
                "bank_name": "HDFC Bank",
                "ifsc_code": "HDFC0001234",
                "account_type": "savings",
                "branch": "Nerul, Navi Mumbai",
                "primary": True
            },
            {
                "account_number": "98765432109876",
                "bank_name": "ICICI Bank",
                "ifsc_code": "ICIC0001234",
                "account_type": "salary",
                "branch": "BKC, Mumbai",
                "primary": False
            }
        ],
        "credit_profile": {
            "credit_score": 780,
            "credit_bureau": "CIBIL",
            "last_updated": "2024-11-15",
            "total_accounts": 5,
            "active_loans": 1,
            "credit_utilization": 25.5,
            "payment_history": "excellent",
            "delinquencies": 0,
            "recent_inquiries": 2
        },
        "loan_history": [
            {
                "loan_id": "LN2022001",
                "loan_type": "Personal Loan",
                "loan_amount": 500000,
                "disbursed_date": "2022-03-15",
                "status": "closed",
                "emi_amount": 15000,
                "outstanding_amount": 0,
                "repayment_track": "excellent"
            }
        ],
        "relationship_manager": "Priya Desai",
        "preferred_language": "English",
        "marital_status": "Married",
        "dependents": 2,
        "existing_customer": True,
        "cibil_consent": True,
        "last_updated": "2024-12-09"
    },
    
    "CUST002": {
        "customer_id": "CUST002",
        "first_name": "Priya",
        "middle_name": None,
        "last_name": "Patel",
        "full_name": "Priya Patel",
        "date_of_birth": "1990-07-22",
        "age": 34,
        "gender": "Female",
        "mobile": "+919876543211",
        "email": "priya.patel@email.com",
        "pan_number": "FGHIJ5678K",
        "aadhaar_number": "2345-6789-0123",
        "kyc_status": "verified",
        "kyc_verified_date": "2024-05-20",
        "account_status": "active",
        "customer_since": "2021-06-10",
        "segment": "gold",
        "addresses": [
            {
                "address_line1": "B-12, Green Valley Society",
                "address_line2": "Andheri West",
                "city": "Mumbai",
                "state": "Maharashtra",
                "pincode": "400053",
                "country": "India",
                "address_type": "residential"
            }
        ],
        "documents": [
            {
                "document_type": "pan_card",
                "document_number": "FGHIJ5678K",
                "verified": True,
                "verified_date": "2024-05-20"
            },
            {
                "document_type": "aadhaar_card",
                "document_number": "2345-6789-0123",
                "verified": True,
                "verified_date": "2024-05-20"
            },
            {
                "document_type": "bank_statement",
                "document_number": "AXIS-ACC-45678",
                "verified": True,
                "verified_date": "2024-11-10"
            }
        ],
        "employment": {
            "employment_type": "self_employed",
            "employer_name": "Patel Design Studio",
            "designation": "Founder & Creative Director",
            "years_of_experience": 8,
            "monthly_income": 85000,
            "annual_income": 1020000,
            "income_verified": True,
            "business_vintage_months": 48
        },
        "bank_accounts": [
            {
                "account_number": "45678901234567",
                "bank_name": "Axis Bank",
                "ifsc_code": "UTIB0001234",
                "account_type": "current",
                "branch": "Andheri West, Mumbai",
                "primary": True
            }
        ],
        "credit_profile": {
            "credit_score": 720,
            "credit_bureau": "CIBIL",
            "last_updated": "2024-10-20",
            "total_accounts": 3,
            "active_loans": 0,
            "credit_utilization": 35.0,
            "payment_history": "good",
            "delinquencies": 0,
            "recent_inquiries": 1
        },
        "loan_history": [],
        "relationship_manager": "Amit Kulkarni",
        "preferred_language": "Hindi",
        "marital_status": "Single",
        "dependents": 0,
        "existing_customer": True,
        "cibil_consent": True,
        "last_updated": "2024-12-08"
    },
    
    "CUST003": {
        "customer_id": "CUST003",
        "first_name": "Amit",
        "middle_name": "Singh",
        "last_name": "Verma",
        "full_name": "Amit Singh Verma",
        "date_of_birth": "1995-11-30",
        "age": 29,
        "gender": "Male",
        "mobile": "+919876543212",
        "email": "amit.verma@email.com",
        "pan_number": "KLMNO9012P",
        "aadhaar_number": "3456-7890-1234",
        "kyc_status": "pending",
        "kyc_verified_date": None,
        "account_status": "active",
        "customer_since": "2024-11-01",
        "segment": "basic",
        "addresses": [
            {
                "address_line1": "Flat 205, Sunrise Apartments",
                "address_line2": "Powai",
                "city": "Mumbai",
                "state": "Maharashtra",
                "pincode": "400076",
                "country": "India",
                "address_type": "residential"
            }
        ],
        "documents": [
            {
                "document_type": "pan_card",
                "document_number": "KLMNO9012P",
                "verified": False,
                "verified_date": None
            },
            {
                "document_type": "aadhaar_card",
                "document_number": "3456-7890-1234",
                "verified": True,
                "verified_date": "2024-11-05"
            }
        ],
        "employment": {
            "employment_type": "salaried",
            "employer_name": "Infosys Technologies",
            "designation": "Software Developer",
            "years_of_experience": 4,
            "monthly_income": 55000,
            "annual_income": 660000,
            "income_verified": False
        },
        "bank_accounts": [
            {
                "account_number": "78901234567890",
                "bank_name": "SBI",
                "ifsc_code": "SBIN0001234",
                "account_type": "savings",
                "branch": "Powai, Mumbai",
                "primary": True
            }
        ],
        "credit_profile": {
            "credit_score": 680,
            "credit_bureau": "CIBIL",
            "last_updated": "2024-11-01",
            "total_accounts": 2,
            "active_loans": 1,
            "credit_utilization": 45.0,
            "payment_history": "fair",
            "delinquencies": 1,
            "recent_inquiries": 3
        },
        "loan_history": [
            {
                "loan_id": "LN2024001",
                "loan_type": "Vehicle Loan",
                "loan_amount": 350000,
                "disbursed_date": "2024-06-15",
                "status": "active",
                "emi_amount": 9500,
                "outstanding_amount": 280000,
                "repayment_track": "good"
            }
        ],
        "relationship_manager": None,
        "preferred_language": "English",
        "marital_status": "Single",
        "dependents": 0,
        "existing_customer": False,
        "cibil_consent": True,
        "last_updated": "2024-12-05"
    },
    
    "CUST004": {
        "customer_id": "CUST004",
        "first_name": "Sneha",
        "middle_name": None,
        "last_name": "Reddy",
        "full_name": "Sneha Reddy",
        "date_of_birth": "1988-02-14",
        "age": 36,
        "gender": "Female",
        "mobile": "+919876543213",
        "email": "sneha.reddy@email.com",
        "pan_number": "PQRST3456U",
        "aadhaar_number": "4567-8901-2345",
        "kyc_status": "verified",
        "kyc_verified_date": "2022-10-10",
        "account_status": "active",
        "customer_since": "2019-04-22",
        "segment": "premium",
        "addresses": [
            {
                "address_line1": "Villa 8, Palm Grove",
                "address_line2": "Juhu",
                "city": "Mumbai",
                "state": "Maharashtra",
                "pincode": "400049",
                "country": "India",
                "address_type": "residential"
            },
            {
                "address_line1": "Reddy Enterprises, 3rd Floor",
                "address_line2": "Worli",
                "city": "Mumbai",
                "state": "Maharashtra",
                "pincode": "400018",
                "country": "India",
                "address_type": "office"
            }
        ],
        "documents": [
            {
                "document_type": "pan_card",
                "document_number": "PQRST3456U",
                "verified": True,
                "verified_date": "2022-10-10"
            },
            {
                "document_type": "aadhaar_card",
                "document_number": "4567-8901-2345",
                "verified": True,
                "verified_date": "2022-10-10"
            },
            {
                "document_type": "itr",
                "document_number": "ITR-2023-2024",
                "verified": True,
                "verified_date": "2024-08-15"
            },
            {
                "document_type": "business_proof",
                "document_number": "GST-123456",
                "verified": True,
                "verified_date": "2024-09-01"
            }
        ],
        "employment": {
            "employment_type": "business",
            "employer_name": "Reddy Enterprises Pvt Ltd",
            "designation": "Managing Director",
            "years_of_experience": 15,
            "monthly_income": 180000,
            "annual_income": 2160000,
            "income_verified": True,
            "business_vintage_months": 120
        },
        "bank_accounts": [
            {
                "account_number": "11223344556677",
                "bank_name": "HDFC Bank",
                "ifsc_code": "HDFC0005678",
                "account_type": "current",
                "branch": "Worli, Mumbai",
                "primary": True
            },
            {
                "account_number": "99887766554433",
                "bank_name": "ICICI Bank",
                "ifsc_code": "ICIC0005678",
                "account_type": "savings",
                "branch": "Juhu, Mumbai",
                "primary": False
            }
        ],
        "credit_profile": {
            "credit_score": 815,
            "credit_bureau": "CIBIL",
            "last_updated": "2024-11-28",
            "total_accounts": 8,
            "active_loans": 2,
            "credit_utilization": 18.5,
            "payment_history": "excellent",
            "delinquencies": 0,
            "recent_inquiries": 1
        },
        "loan_history": [
            {
                "loan_id": "LN2020005",
                "loan_type": "Home Loan",
                "loan_amount": 8000000,
                "disbursed_date": "2020-05-10",
                "status": "active",
                "emi_amount": 75000,
                "outstanding_amount": 6500000,
                "repayment_track": "excellent"
            },
            {
                "loan_id": "LN2023010",
                "loan_type": "Business Loan",
                "loan_amount": 3000000,
                "disbursed_date": "2023-03-20",
                "status": "active",
                "emi_amount": 55000,
                "outstanding_amount": 2100000,
                "repayment_track": "excellent"
            }
        ],
        "relationship_manager": "Vikram Malhotra",
        "preferred_language": "English",
        "marital_status": "Married",
        "dependents": 2,
        "existing_customer": True,
        "cibil_consent": True,
        "last_updated": "2024-12-07"
    }
}


# ============ API ENDPOINTS ============

@app.get("/")
def root():
    return {
        "service": "T.A.R.A.N.G. CRM & KYC API",
        "status": "running",
        "version": "1.0.0",
        "total_customers": len(CRM_DATABASE),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/customers", response_model=List[Dict])
def get_all_customers(segment: Optional[str] = None, kyc_status: Optional[KYCStatus] = None,
                      limit: int = Query(10, ge=1, le=100)):
    customers = list(CRM_DATABASE.values())

    if segment:
        customers = [c for c in customers if c["segment"] == segment]

    if kyc_status:
        customers = [c for c in customers if c["kyc_status"] == kyc_status]

    return customers[:limit]

@app.get("/api/v1/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: str):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    return CRM_DATABASE[customer_id]

@app.get("/api/v1/customers/{customer_id}/summary")
def get_customer_summary(customer_id: str):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]

    return {
        "customer_id": customer_id,
        "name": c["full_name"],
        "age": c["age"],
        "segment": c["segment"],
        "kyc_status": c["kyc_status"],
        "credit_score": c["credit_profile"]["credit_score"],
        "monthly_income": c["employment"]["monthly_income"],
        "active_loans": len([l for l in c["loan_history"] if l["status"] == "active"]),
        "total_outstanding": sum(l["outstanding_amount"] for l in c["loan_history"] if l["status"] == "active"),
        "account_status": c["account_status"],
        "customer_since": c["customer_since"],
        "relationship_manager": c.get("relationship_manager")
    }

@app.post("/api/v1/customers/{customer_id}/update-income")
def update_income(customer_id: str, monthly_income: float, verified: bool = False):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]
    c["employment"]["monthly_income"] = monthly_income
    c["employment"]["annual_income"] = monthly_income * 12
    c["employment"]["income_verified"] = verified
    c["last_updated"] = datetime.now().strftime("%Y-%m-%d")

    return {"message": "Income updated successfully", "customer_id": customer_id}

@app.get("/api/v1/customers/{customer_id}/kyc")
def get_kyc_status(customer_id: str):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]

    return {
        "customer_id": customer_id,
        "kyc_status": c["kyc_status"],
        "kyc_verified_date": c.get("kyc_verified_date"),
        "documents": c["documents"],
        "total_documents": len(c["documents"]),
        "verified_documents": len([d for d in c["documents"] if d["verified"]]),
        "pending_documents": len([d for d in c["documents"] if not d["verified"]])
    }

@app.get("/api/v1/customers/{customer_id}/credit")
def get_credit(customer_id: str):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]

    return {
        "customer_id": customer_id,
        "credit_profile": c["credit_profile"],
        "loan_history": c["loan_history"]
    }

@app.get("/api/v1/customers/{customer_id}/employment")
def get_employment(customer_id: str):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]

    return {
        "customer_id": customer_id,
        "employment": c["employment"],
        "income_verified": c["employment"]["income_verified"]
    }

@app.get("/api/v1/customers/{customer_id}/documents")
def get_documents(customer_id: str):
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]
    
    return {
        "customer_id": customer_id,
        "documents": c["documents"]
    }

@app.post("/api/v1/kyc/verify", response_model=KYCVerificationResponse)
def verify_kyc(request: KYCVerificationRequest):
    if request.customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[request.customer_id]
    verified, failed = [], []

    for doc_type in request.documents_to_verify:
        doc = next((d for d in c["documents"] if d["document_type"] == doc_type), None)
        if doc:
            doc["verified"] = True
            doc["verified_date"] = datetime.now().strftime("%Y-%m-%d")
            verified.append(doc_type)
        else:
            failed.append({"document_type": doc_type, "reason": "Document not found"})

    if all(any(d["document_type"] == dt and d["verified"] for d in c["documents"]) 
           for dt in ["pan_card", "aadhaar_card"]):
        c["kyc_status"] = "verified"

    return KYCVerificationResponse(
        customer_id=request.customer_id,
        verification_id=f"VER{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000,9999)}",
        status="completed" if not failed else "partial",
        verified_documents=verified,
        failed_documents=failed,
        timestamp=datetime.now().isoformat()
    )

@app.get("/api/v1/customers/search")
def search_customers(
    query: str = Query(..., min_length=3),
    search_by: str = Query("name", regex="^(name|mobile|email|pan|customer_id)$")
):
    q = query.lower()
    results = []

    for c in CRM_DATABASE.values():
        if search_by == "name" and q in c["full_name"].lower():
            results.append(c)
        elif search_by == "mobile" and q in c["mobile"]:
            results.append(c)
        elif search_by == "email" and q in c["email"].lower():
            results.append(c)
        elif search_by == "pan" and q.upper() in c["pan_number"]:
            results.append(c)
        elif search_by == "customer_id" and q.upper() in c["customer_id"]:
            results.append(c)

    return {"query": query, "results": results}

@app.get("/api/v1/customers/{customer_id}/eligibility-check")
def check_loan_eligibility(customer_id: str):
    """
    Lightweight eligibility check
    """
    if customer_id not in CRM_DATABASE:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = CRM_DATABASE[customer_id]
    credit = c["credit_profile"]
    income = c["employment"]["monthly_income"]

    if credit["credit_score"] < 600:
        eligible = False
    else:
        eligible = True

    return {
        "customer_id": customer_id,
        "credit_score": credit["credit_score"],
        "monthly_income": income,
        "eligible": eligible
    }

# ============ RUN SERVER ============

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting T.A.R.A.N.G. CRM & KYC API Server...")
    print("📝 API Documentation: http://localhost:8001/docs")
    print("🔍 Alternative docs: http://localhost:8001/redoc")
    uvicorn.run(app, host="0.0.0.0", port=8001)
