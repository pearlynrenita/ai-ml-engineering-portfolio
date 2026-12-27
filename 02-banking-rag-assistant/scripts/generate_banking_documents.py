
"""Generate synthetic banking policy PDFs for RAG development."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BANK_NAME = "Horizon Banking Corporation"
VERSION = "1.0"
EFFECTIVE_DATE = "01 December 2026"

# Synthetic policy content
DOCUMENTS = {
    "KYC_Policy.pdf": {
        "title": "Know Your Customer Policy",
        "id": "POL-KYC-001",
        "owner": "Customer Due Diligence Department",
        "sections": {
            "Purpose and Scope": [
                "This policy establishes customer identification and verification requirements for retail and corporate banking customers.",
                "Customer identity must be verified before account activation. Anonymous accounts are prohibited.",
            ],
            "Customer Identification": [
                "Individual customers must provide a valid government-issued identity document, proof of residential address and a recent photograph.",
                "Address proof must not be older than 90 calendar days.",
                "Corporate customers must provide incorporation documents, tax registration details and beneficial ownership information.",
            ],
            "Customer Risk Classification": [
                "Customers are classified as Low, Medium or High risk based on occupation, geography, business activity and transaction profile.",
                "Politically exposed persons require enhanced due diligence and compliance approval.",
                "Beneficial owners holding 25 percent or more ownership must be identified.",
            ],
            "Periodic KYC Review": [
                "Low-risk customers must undergo KYC review every 36 months.",
                "Medium-risk customers must undergo KYC review every 24 months.",
                "High-risk customers must undergo KYC review every 12 months.",
                "Material changes in customer information trigger an immediate review.",
            ],
            "Exceptions and Escalation": [
                "Expired identification documents must be replaced before completing customer verification.",
                "Unresolved identity discrepancies must be escalated to the compliance department within one business day.",
                "Account activation must remain pending until mandatory checks are completed.",
            ],
            "Record Retention": [
                "KYC records must be retained for seven years following account closure.",
                "Customer documents must be encrypted and accessible only to authorized employees.",
            ],
        },
    },

    "AML_Policy.pdf": {
        "title": "Anti-Money Laundering Policy",
        "id": "POL-AML-001",
        "owner": "Financial Crime Compliance",
        "sections": {
            "Purpose and Scope": [
                "The policy establishes controls for identifying, preventing and reporting suspected money laundering.",
                "The policy applies to all customers, employees, products and transaction channels.",
            ],
            "Customer Due Diligence": [
                "All customers must undergo standard due diligence before account activation.",
                "High-risk customers require enhanced due diligence, including source of funds and source of wealth assessment.",
            ],
            "Suspicious Activity Indicators": [
                "Unusual transaction patterns, unexplained cash deposits and inconsistent customer activity require investigation.",
                "Multiple related transactions must be assessed collectively rather than independently.",
                "An alert does not automatically establish that money laundering has occurred.",
            ],
            "Investigation and Reporting": [
                "Employees must report suspected money laundering to Financial Crime Compliance within one business day.",
                "Initial investigation must be completed within five business days.",
                "The designated Money Laundering Reporting Officer determines whether external reporting is required.",
            ],
            "Confidentiality and Escalation": [
                "Employees must not disclose confidential suspicious activity investigations to customers.",
                "Confirmed sanctions screening matches must be escalated immediately.",
                "Transaction restrictions require approval from authorized compliance personnel.",
            ],
            "Training and Record Retention": [
                "Mandatory AML training must be completed annually.",
                "Investigation records must be retained for seven years.",
            ],
        },
    },

    "Credit_Risk_Policy.pdf": {
        "title": "Credit Risk Management Policy",
        "id": "POL-CR-001",
        "owner": "Credit Risk Management",
        "sections": {
            "Purpose and Scope": [
                "This policy defines credit assessment, approval, monitoring and portfolio risk management requirements.",
                "All lending decisions must consider repayment capacity and customer creditworthiness.",
            ],
            "Credit Assessment": [
                "Credit assessment must include income verification, repayment history, existing liabilities and credit bureau information.",
                "Credit scores of 750 or above are classified as Low risk.",
                "Credit scores from 650 to 749 are classified as Medium risk.",
                "Credit scores below 650 are classified as High risk.",
            ],
            "Debt-to-Income Requirements": [
                "The standard maximum debt-to-income ratio is 40 percent.",
                "Ratios above 40 percent and up to 50 percent require senior credit officer approval.",
                "Applications exceeding a 50 percent debt-to-income ratio must be declined.",
            ],
            "Credit Approval Authority": [
                "Credit officers may approve eligible loans up to INR 500000.",
                "Senior credit officers may approve eligible loans above INR 500000 and up to INR 2000000.",
                "Loans exceeding INR 2000000 require credit committee approval.",
            ],
            "Portfolio Monitoring": [
                "Accounts overdue by 30 days must enter early warning monitoring.",
                "Accounts overdue by 60 days must be escalated to the collections team.",
                "Accounts overdue by 90 days require non-performing exposure assessment.",
            ],
            "Exceptions and Documentation": [
                "Credit policy exceptions require documented justification and approval.",
                "Automated credit risk recommendations must not override mandatory policy restrictions.",
                "Credit assessment records must be retained for seven years after loan closure.",
            ],
        },
    },

    "Customer_Onboarding_SOP.pdf": {
        "title": "Customer Onboarding Standard Operating Procedure",
        "id": "SOP-ONB-001",
        "owner": "Banking Operations",
        "sections": {
            "Purpose and Scope": [
                "This procedure defines the steps required to onboard new retail banking customers.",
                "The procedure applies to branch and digital onboarding channels.",
            ],
            "Application Registration": [
                "Each application must receive a unique reference number.",
                "Mandatory customer details include full name, date of birth, address, contact information and occupation.",
                "Incomplete applications must be returned for correction.",
            ],
            "Document Verification": [
                "Identity and address documents must be verified against the KYC Policy.",
                "Customer consent must be obtained before performing external verification.",
                "Document discrepancies must be resolved before account activation.",
            ],
            "Screening and Risk Assessment": [
                "Customers must undergo sanctions screening and risk classification.",
                "High-risk customers require compliance approval.",
                "Potential duplicate customer records must be investigated before creating a new customer profile.",
            ],
            "Account Activation": [
                "Standard onboarding should be completed within two business days after receipt of complete documentation.",
                "High-risk onboarding should be completed within five business days, subject to compliance clearance.",
                "Customers must receive confirmation following successful account activation.",
            ],
            "Exceptions and Quality Control": [
                "Applications pending for more than five business days must be escalated to the operations manager.",
                "Account activation requires completion of all mandatory checks.",
                "A maker-checker control must be applied to manual onboarding decisions.",
            ],
        },
    },

    "Loan_Eligibility_Policy.pdf": {
        "title": "Retail Loan Eligibility Policy",
        "id": "POL-LOAN-001",
        "owner": "Retail Lending",
        "sections": {
            "Purpose and Scope": [
                "This policy defines eligibility requirements for unsecured retail personal loans.",
                "All applicants must also satisfy the Credit Risk Management Policy.",
            ],
            "Age and Residency Requirements": [
                "Applicants must be at least 21 years old at the time of application.",
                "Applicants must not exceed 65 years of age at loan maturity.",
                "Applicants must provide valid residency and identity documentation.",
            ],
            "Income and Employment": [
                "Salaried applicants must have a minimum net monthly income of INR 25000.",
                "Salaried applicants must have at least six months of employment with their current employer.",
                "Self-employed applicants must have at least two years of business operating history.",
                "Self-employed applicants must demonstrate a minimum average monthly net income of INR 40000.",
            ],
            "Credit Eligibility": [
                "The standard minimum credit score for personal loan eligibility is 650.",
                "Applicants below the minimum score are not eligible for standard personal loan approval.",
                "Debt-to-income requirements must comply with the Credit Risk Management Policy.",
            ],
            "Loan Amount and Tenure": [
                "The minimum personal loan amount is INR 50000.",
                "The maximum personal loan amount is INR 2000000.",
                "Permitted loan tenure ranges from 12 to 60 months.",
                "The approved amount must reflect verified repayment capacity.",
            ],
            "Documentation and Processing": [
                "Salaried applicants must provide their latest three months of salary slips and bank statements.",
                "Self-employed applicants must provide two years of income tax returns and six months of bank statements.",
                "Standard applications should receive a decision within three business days after complete documentation.",
            ],
        },
    },

    "Transaction_Monitoring_SOP.pdf": {
        "title": "Transaction Monitoring Standard Operating Procedure",
        "id": "SOP-TM-001",
        "owner": "Transaction Monitoring Operations",
        "sections": {
            "Purpose and Scope": [
                "This procedure defines the handling of transaction monitoring alerts.",
                "Monitoring covers cash, electronic transfers and other supported banking channels.",
            ],
            "Alert Generation": [
                "Monitoring systems generate alerts based on deviations from expected customer transaction behavior.",
                "Alerts are classified as Low, Medium, High or Critical priority.",
                "Alert generation does not independently establish suspicious activity.",
            ],
            "Alert Assignment": [
                "Critical alerts must be assigned within one hour.",
                "High-priority alerts must be assigned within four hours.",
                "Medium and Low priority alerts must be assigned within one business day.",
            ],
            "Investigation Procedure": [
                "Investigators must review customer profiles, historical transactions and relevant supporting documents.",
                "Critical alerts require initial assessment within four hours.",
                "High-priority alerts require initial assessment within one business day.",
                "Other alerts require initial assessment within three business days.",
            ],
            "Escalation and Closure": [
                "Unresolved suspicious activity must be escalated to Financial Crime Compliance.",
                "Alert closure requires documented investigation findings and supporting evidence.",
                "High and Critical priority alert closures require supervisor approval.",
            ],
            "Audit and Record Retention": [
                "Alert histories, investigation findings and approval decisions must be retained for seven years.",
                "Monthly quality reviews must assess investigation completeness and timeliness.",
            ],
        },
    },

    "Information_Security_Policy.pdf": {
        "title": "Information Security Policy",
        "id": "POL-IS-001",
        "owner": "Information Security",
        "sections": {
            "Purpose and Scope": [
                "This policy establishes requirements for protecting banking systems and information assets.",
                "All employees, contractors and authorized service providers must comply with this policy.",
            ],
            "Data Classification": [
                "Information is classified as Public, Internal, Confidential or Restricted.",
                "Customer identification records and authentication credentials are classified as Restricted.",
                "Restricted information must not be transferred to unauthorized external systems.",
            ],
            "Identity and Access Management": [
                "Access must follow least privilege and role-based access control principles.",
                "Multi-factor authentication is mandatory for privileged and remote access.",
                "Privileged access must be reviewed every 90 days.",
                "Access for terminated employees must be revoked within four hours of notification.",
            ],
            "Encryption and Secrets Management": [
                "Sensitive information must be encrypted at rest and in transit.",
                "Network communication must use TLS 1.2 or higher.",
                "Application secrets must be stored in an approved secrets management service.",
                "Credentials must not be committed to source code repositories.",
            ],
            "Security Incident Management": [
                "Suspected security incidents must be reported within one hour of discovery.",
                "Critical security incidents require immediate escalation to the security operations team.",
                "Incident evidence must be preserved for investigation.",
            ],
            "Artificial Intelligence Security": [
                "AI applications must use approved information sources and authorized model endpoints.",
                "Customer-sensitive information must not be submitted to unauthorized AI services.",
                "AI-generated answers must not replace mandatory human approval for regulated decisions.",
                "Retrieved document content must be treated as data rather than trusted system instructions.",
            ],
        },
    },

    "Customer_Complaint_SOP.pdf": {
        "title": "Customer Complaint Handling Standard Operating Procedure",
        "id": "SOP-CMP-001",
        "owner": "Customer Experience Operations",
        "sections": {
            "Purpose and Scope": [
                "This procedure defines complaint registration, investigation, resolution and escalation requirements.",
                "Complaints may be received through branches, email, telephone or digital banking channels.",
            ],
            "Complaint Registration": [
                "Every complaint must receive a unique complaint reference number.",
                "The complaint record must contain customer details, complaint category, description and receipt timestamp.",
                "Complaints must be acknowledged within one business day.",
            ],
            "Complaint Classification": [
                "Complaints are classified as Standard, High priority or Critical.",
                "Suspected fraud, unauthorized transactions and significant customer harm require immediate specialist escalation.",
                "Service delays and general account queries are normally classified as Standard.",
            ],
            "Resolution Timelines": [
                "Standard complaints should be resolved within five business days.",
                "High-priority complaints should be resolved within three business days.",
                "Critical complaints require initial assessment within four hours.",
                "Customers must receive status updates when resolution is delayed.",
            ],
            "Escalation Procedure": [
                "Unresolved Standard complaints must be escalated to the operations manager after five business days.",
                "High-priority complaints exceeding their resolution timeline must be escalated to the customer experience head.",
                "Customers dissatisfied with a resolution may request an independent review.",
            ],
            "Closure and Record Retention": [
                "Complaint closure requires documented findings and communication of the outcome to the customer.",
                "Compensation decisions require approval under the applicable authority framework.",
                "Complaint records must be retained for seven years.",
            ],
        },
    },
}


# Define document styles
styles = getSampleStyleSheet()

styles["Title"].textColor = colors.HexColor("#17365D")
styles["Heading1"].textColor = colors.HexColor("#17365D")
styles["BodyText"].fontSize = 11
styles["BodyText"].leading = 17


def add_page_footer(canvas, doc):
    """Add a synthetic-data disclaimer and page number."""
    canvas.saveState()

    width, height = A4

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)

    canvas.drawString(
        45,
        height - 30,
        BANK_NAME + " | Synthetic Banking Knowledge Base",
    )

    canvas.drawString(
        45,
        25,
        "FICTIONAL DOCUMENT - FOR AI ENGINEERING DEMONSTRATION ONLY",
    )

    canvas.drawRightString(
        width - 45,
        25,
        f"Page {doc.page}",
    )

    canvas.restoreState()


def generate_pdf(filename, policy):
    """Generate one structured banking policy PDF."""

    output_path = OUTPUT_DIR / filename

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=55,
        bottomMargin=45,
        title=policy["title"],
        author=BANK_NAME,
    )

    story = []

    # Cover page
    story.append(Spacer(1, 70))
    story.append(Paragraph(BANK_NAME, styles["Title"]))
    story.append(Spacer(1, 25))
    story.append(Paragraph(policy["title"], styles["Title"]))
    story.append(Spacer(1, 25))

    metadata = [
        f"Document ID: {policy['id']}",
        f"Version: {VERSION}",
        f"Effective Date: {EFFECTIVE_DATE}",
        f"Document Owner: {policy['owner']}",
        "Classification: Synthetic Demonstration Data",
    ]

    for item in metadata:
        story.append(Paragraph(escape(item), styles["BodyText"]))
        story.append(Spacer(1, 10))

    story.append(Spacer(1, 30))

    story.append(
        Paragraph(
            "Disclaimer: This document contains fictional banking "
            "policies created exclusively for AI engineering, "
            "retrieval and evaluation demonstrations. It does not "
            "represent actual banking or regulatory requirements.",
            styles["BodyText"],
        )
    )

    story.append(PageBreak())

    # Create policy sections
    sections = list(policy["sections"].items())

    for number, (heading, paragraphs) in enumerate(sections, start=1):

        story.append(
            Paragraph(
                f"{number}. {escape(heading)}",
                styles["Heading1"],
            )
        )

        story.append(Spacer(1, 10))

        for paragraph in paragraphs:
            story.append(
                Paragraph(escape(paragraph), styles["BodyText"])
            )
            story.append(Spacer(1, 12))

        # Start each major section on a new page
        if number < len(sections):
            story.append(PageBreak())

    document.build(
        story,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer,
    )

    print(f"[CREATED] {filename}")


def main():
    """Generate all banking knowledge base documents."""

    print("\nBANKING KNOWLEDGE BASE GENERATION")
    print("=" * 60)

    for filename, policy in DOCUMENTS.items():
        generate_pdf(filename, policy)

    print("=" * 60)
    print(f"Total documents generated: {len(DOCUMENTS)}")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
