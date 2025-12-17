"""
T.A.R.A.N.G. Sanction Letter Generator
Generates automated PDF sanction letters with repayment schedules
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT, TA_JUSTIFY
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import os
from typing import Dict, List, Optional
import json

class SanctionLetterGenerator:
    """Generate professional loan sanction letters"""
    
    def __init__(self, output_dir: str = "sanction_letters"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a365d'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c5282'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        ))
        
        # Body text
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=16
        ))
        
        # Highlight text
        self.styles.add(ParagraphStyle(
            name='Highlight',
            parent=self.styles['BodyText'],
            fontSize=11,
            textColor=colors.HexColor('#c05621'),
            fontName='Helvetica-Bold'
        ))
    
    def calculate_emi(self, principal: float, rate: float, tenure_months: int) -> float:
        """Calculate EMI using standard formula"""
        r = rate / (12 * 100)
        emi = principal * r * ((1 + r) ** tenure_months) / (((1 + r) ** tenure_months) - 1)
        return round(emi, 2)
    
    def generate_repayment_schedule(
        self, 
        principal: float, 
        rate: float, 
        tenure_months: int,
        disbursement_date: datetime
    ) -> List[Dict]:
        """Generate complete EMI repayment schedule"""
        emi = self.calculate_emi(principal, rate, tenure_months)
        balance = principal
        schedule = []
        
        monthly_rate = rate / (12 * 100)
        
        for month in range(1, tenure_months + 1):
            # Calculate due date
            due_date = disbursement_date + relativedelta(months=month)
            
            # Calculate interest and principal components
            interest_amount = balance * monthly_rate
            principal_amount = emi - interest_amount
            balance = balance - principal_amount
            
            # Handle last EMI rounding
            if month == tenure_months:
                principal_amount += balance
                balance = 0
            
            schedule.append({
                "installment_no": month,
                "due_date": due_date.strftime("%d-%b-%Y"),
                "emi_amount": round(emi, 2),
                "principal": round(principal_amount, 2),
                "interest": round(interest_amount, 2),
                "balance": round(max(0, balance), 2)
            })
        
        return schedule
    
    def generate_sanction_letter(
        self,
        loan_data: Dict,
        customer_data: Dict,
        save_path: Optional[str] = None
        
    ) -> str:
        """
        Generate sanction letter PDF
        
        Args:
            loan_data: Dictionary with loan details
            customer_data: Dictionary with customer details
            save_path: Optional custom save path
            
        Returns:
            Path to generated PDF
        """
        # Generate filename
        if not save_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sanction_letter_{customer_data['customer_id']}_{timestamp}.pdf"
            save_path = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            save_path,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=50,
            bottomMargin=50
        )
        
        # Container for PDF elements
        story = []
        
        # Add header
        story.extend(self._create_header(loan_data))
        
        # Add customer details
        story.extend(self._create_customer_section(customer_data, loan_data))
        
        # Add loan details
        story.extend(self._create_loan_details(loan_data))
        
        # Add repayment schedule
        story.extend(self._create_repayment_schedule(loan_data))
        
        # Add terms and conditions
        story.extend(self._create_terms_conditions(loan_data))
        
        # Add footer/signature section
        story.extend(self._create_footer(loan_data))
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ Sanction letter generated: {save_path}")
        return save_path
    
    def _create_header(self, loan_data: Dict) -> List:
        """Create letter header"""
        elements = []
        
        # Company name
        company = Paragraph(
            "<b>T.A.R.A.N.G. FINANCIAL SERVICES</b>",
            self.styles['CustomTitle']
        )
        elements.append(company)
        
        # Company address
        address_text = """
        <font size=9>
        Mumbai Head Office, 123 Financial District, BKC<br/>
        Mumbai - 400051, Maharashtra, India<br/>
        Phone: +91-22-12345678 | Email: loans@tarang.com | Web: www.tarang.com
        </font>
        """
        address = Paragraph(address_text, self.styles['BodyText'])
        elements.append(address)
        elements.append(Spacer(1, 0.3*inch))
        
        # Letter title
        title = Paragraph(
            "<b>LOAN SANCTION LETTER</b>",
            self.styles['CustomTitle']
        )
        elements.append(title)
        
        # Reference number and date
        ref_date = f"""
        <font size=10>
        <b>Reference No:</b> {loan_data.get('sanction_id', 'N/A')}<br/>
        <b>Date:</b> {datetime.now().strftime('%d %B, %Y')}
        </font>
        """
        elements.append(Paragraph(ref_date, self.styles['BodyText']))
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_customer_section(self, customer_data: Dict,loan_data: Dict) -> List:
        """Create customer details section"""
        elements = []
        
        customer_info = f"""
        <b>To,</b><br/>
        <b>{customer_data.get('full_name', 'N/A')}</b><br/>
        {customer_data.get('address', 'N/A')}<br/>
        Mobile: {customer_data.get('mobile', 'N/A')}<br/>
        Email: {customer_data.get('email', 'N/A')}<br/>
        Customer ID: {customer_data.get('customer_id', 'N/A')}
        """
        elements.append(Paragraph(customer_info, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Greeting
        greeting = f"Dear {customer_data.get('first_name', 'Customer')},"
        elements.append(Paragraph(greeting, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Approval message
        approval_text = f"""
        We are pleased to inform you that your loan application has been <b>APPROVED</b> 
        by T.A.R.A.N.G. Financial Services. This sanction letter outlines the terms and 
        conditions of your {loan_data.get('loan_type', 'loan')} as agreed upon.
        """
        elements.append(Paragraph(approval_text, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_loan_details(self, loan_data: Dict) -> List:
        """Create loan details table"""
        elements = []
        
        # Section title
        title = Paragraph("<b>LOAN DETAILS</b>", self.styles['CustomSubtitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.1*inch))
        
        # Calculate EMI
        emi = self.calculate_emi(
            loan_data['sanctioned_amount'],
            loan_data['interest_rate'],
            loan_data['tenure_months']
        )
        
        # Calculate total payment
        total_payment = emi * loan_data['tenure_months']
        total_interest = total_payment - loan_data['sanctioned_amount']
        
        # Loan details data
        details = [
            ['Loan Type', loan_data.get('loan_type', 'N/A')],
            ['Sanctioned Amount', f"₹ {loan_data['sanctioned_amount']:,.2f}"],
            ['Interest Rate', f"{loan_data['interest_rate']:.2f}% per annum"],
            ['Loan Tenure', f"{loan_data['tenure_months']} months ({loan_data['tenure_months']//12} years)"],
            ['EMI Amount', f"₹ {emi:,.2f}"],
            ['Processing Fee', f"₹ {loan_data.get('processing_fee', 0):,.2f}" + 
                              (' (WAIVED)' if loan_data.get('processing_fee_waived', False) else '')],
            ['Total Interest Payable', f"₹ {total_interest:,.2f}"],
            ['Total Amount Payable', f"₹ {total_payment:,.2f}"],
            ['First EMI Due Date', loan_data.get('first_emi_date', 'TBD')],
            ['Disbursement Date', loan_data.get('disbursement_date', 'Within 7 working days')]
        ]
        
        # Create table
        table = Table(details, colWidths=[3*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e2e8f0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_repayment_schedule(self, loan_data: Dict) -> List:
        """Create repayment schedule table"""
        elements = []
        
        # Section title
        title = Paragraph("<b>REPAYMENT SCHEDULE</b>", self.styles['CustomSubtitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.1*inch))
        
        # Note about schedule
        note = Paragraph(
            "<i>Below is your complete EMI repayment schedule. Please ensure timely payments to maintain a good credit history.</i>",
            self.styles['BodyText']
        )
        elements.append(note)
        elements.append(Spacer(1, 0.1*inch))
        
        # Generate schedule
        disbursement_date = datetime.strptime(
            loan_data.get('disbursement_date', datetime.now().strftime('%d-%b-%Y')),
            '%d-%b-%Y'
        ) if isinstance(loan_data.get('disbursement_date'), str) else datetime.now()
        
        schedule = self.generate_repayment_schedule(
            loan_data['sanctioned_amount'],
            loan_data['interest_rate'],
            loan_data['tenure_months'],
            disbursement_date
        )
        
        # Show first 12 months (or all if less than 12)
        display_schedule = schedule[:12]
        
        # Table headers
        data = [['EMI No.', 'Due Date', 'EMI Amount', 'Principal', 'Interest', 'Balance']]
        
        # Add schedule data
        for row in display_schedule:
            data.append([
                str(row['installment_no']),
                row['due_date'],
                f"₹ {row['emi_amount']:,.2f}",
                f"₹ {row['principal']:,.2f}",
                f"₹ {row['interest']:,.2f}",
                f"₹ {row['balance']:,.2f}"
            ])
        
        # Create table
        table = Table(data, colWidths=[0.7*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')])
        ]))
        
        elements.append(table)
        
        if len(schedule) > 12:
            note = Paragraph(
                f"<i>Showing first 12 installments. Complete schedule of {len(schedule)} EMIs will be provided separately.</i>",
                self.styles['BodyText']
            )
            elements.append(Spacer(1, 0.1*inch))
            elements.append(note)
        
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_terms_conditions(self, loan_data: Dict) -> List:
        """Create terms and conditions section"""
        elements = []
        
        # Section title
        title = Paragraph("<b>TERMS AND CONDITIONS</b>", self.styles['CustomSubtitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.1*inch))
        
        terms = [
            "The loan amount will be disbursed to your registered bank account within 7 working days upon submission of all required documents.",
            "EMI payments must be made on or before the due date each month through NACH/ECS auto-debit or other approved payment methods.",
            f"Late payment charges of ₹{loan_data.get('late_payment_penalty', 500)} will be levied for each delayed EMI payment.",
            f"Prepayment/foreclosure charges: {loan_data.get('prepayment_charges', '2% of outstanding amount')} (after 12 months, prepayment charges may be waived).",
            "The loan is subject to submission and verification of all required KYC documents, income proof, and address proof.",
            "The borrower must maintain adequate balance in the designated bank account for auto-debit of EMIs.",
            "In case of 3 consecutive EMI defaults, the loan will be classified as NPA and reported to credit bureaus (CIBIL/Experian).",
            "The bank reserves the right to recall the entire outstanding loan amount in case of misrepresentation of facts or non-compliance.",
            "This sanction is valid for 30 days from the date of issue. Post validity, fresh sanction will be required.",
            "All applicable taxes, stamp duty, and registration charges are to be borne by the borrower.",
            "Insurance: Loan protection insurance is recommended but not mandatory.",
            "The borrower agrees to the use of digital signature and electronic communication for loan documentation."
        ]
        
        for i, term in enumerate(terms, 1):
            para = Paragraph(f"{i}. {term}", self.styles['CustomBody'])
            elements.append(para)
            elements.append(Spacer(1, 0.08*inch))
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_footer(self, loan_data: Dict) -> List:
        """Create footer with signature section"""
        elements = []
        
        # Acceptance text
        acceptance = """
        <b>ACCEPTANCE:</b><br/>
        I/We have read and understood all the terms and conditions mentioned above and 
        hereby accept the loan sanction as per the stated terms.
        """
        elements.append(Paragraph(acceptance, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Signature section
        sig_data = [
            ['', ''],
            ['_______________________', '_______________________'],
            ['Borrower Signature', 'Authorized Signatory'],
            ['', 'T.A.R.A.N.G. Financial Services'],
            ['Date: ______________', f"Date: {datetime.now().strftime('%d-%b-%Y')}"]
        ]
        
        sig_table = Table(sig_data, colWidths=[3*inch, 3*inch])
        sig_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5)
        ]))
        
        elements.append(sig_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Contact information
        contact = """
        <b>For any queries, please contact:</b><br/>
        Customer Care: 1800-123-4567 (Toll Free)<br/>
        Email: support@tarang.com<br/>
        Website: www.tarang.com
        """
        elements.append(Paragraph(contact, self.styles['BodyText']))
        
        # Disclaimer
        elements.append(Spacer(1, 0.2*inch))
        disclaimer = Paragraph(
            "<i><font size=8>This is a computer-generated document and does not require a physical signature. "
            "Please verify the digital signature using the reference number provided.</font></i>",
            self.styles['BodyText']
        )
        elements.append(disclaimer)
        
        return elements

# ============ USAGE EXAMPLE ============

def generate_sample_sanction_letter():
    """Generate a sample sanction letter"""
    
    # Sample loan data
    loan_data = {
        'sanction_id': 'SANC2024120900123',
        'loan_type': 'Personal Loan',
        'sanctioned_amount': 500000,
        'interest_rate': 11.5,
        'tenure_months': 36,
        'processing_fee': 5000,
        'processing_fee_waived': False,
        'first_emi_date': '15-Jan-2025',
        'disbursement_date': '20-Dec-2024',
        'late_payment_penalty': 500,
        'prepayment_charges': '2% of outstanding amount'
    }
    
    # Sample customer data
    customer_data = {
        'customer_id': 'CUST001',
        'full_name': 'Rajesh Kumar Sharma',
        'first_name': 'Rajesh',
        'address': 'A-304, Silver Oak Apartments, Sector 21, Nerul, Navi Mumbai - 400706',
        'mobile': '+91-9876543210',
        'email': 'rajesh.sharma@email.com'
    }
    
    # Generate letter
    generator = SanctionLetterGenerator()
    pdf_path = generator.generate_sanction_letter(loan_data, customer_data)
    
    print(f"\n✅ Sanction letter generated successfully!")
    print(f"📄 File location: {pdf_path}")
    
    return pdf_path

if __name__ == "__main__":
    print("="*70)
    print("T.A.R.A.N.G. SANCTION LETTER GENERATOR")
    print("="*70)
    
    # Generate sample letter
    generate_sample_sanction_letter()
    
    print("\n" + "="*70)
    print("✅ Generation Complete!")
    print("="*70)