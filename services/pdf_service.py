from fpdf import FPDF
from datetime import datetime
import random

# ===============================
# Custom PDF Class (header/footer)
# ===============================
class PDFWithHeaderFooter(FPDF):
    def header(self):
        # Blue header bar
        self.set_fill_color(0, 121, 184)
        self.rect(0, 0, 210, 12, 'F')

        # White website text (center)
        self.set_y(4)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.cell(0, 5, "https://www.nextlooptechnologies.com/", align="C")
        self.ln(10)

        # Reset text color
        self.set_text_color(0, 0, 0)

    def footer(self):
        # Blue footer bar
        self.set_fill_color(0, 121, 184)
        self.rect(0, 285, 210, 12, 'F')

        # White website text (center)
        self.set_y(-10)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.cell(0, 5, "https://www.nextlooptechnologies.com/", align="C")

        self.set_text_color(0, 0, 0)


# ===============================
# MAIN INVOICE GENERATOR FUNCTION
# ===============================
def generate_invoice_pdf(
    company,
    company_address,
    company_gst,
    customer_name,
    customer_gst,
    items,
    subtotal,
    gst_amount,
    grand_total,
    filename,
    currency="Rs.",
    logo_path=None,
):

    # Auto Invoice Metadata
    invoice_number = f"INV-{random.randint(10000, 99999)}"
    issue_date = datetime.now().strftime("%d-%m-%Y")

    pdf = PDFWithHeaderFooter("P", "mm", "A4")
    pdf.add_page()

    # ---------------------------
    # Start tracking content zone
    # ---------------------------
    content_start_y = pdf.get_y()
    # =============================
    # Invoice Title
    # =============================
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "INVOICE", ln=True, align="C")

    pdf.ln(4)

    # =============================
    # Company Header
    # =============================
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(100, 8, company, ln=False)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"Invoice No: {invoice_number}", ln=True, align="R")

    if company_gst:
        pdf.cell(100, 6, f"GSTIN: {company_gst}", ln=False)
        pdf.cell(0, 6, f"Issue Date: {issue_date}", ln=True, align="R")

    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 5, company_address)

    pdf.ln(4)

    # =============================
    # Customer Block
    # =============================
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Billed To:", ln=True)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, customer_name, ln=True)

    if customer_gst:
        pdf.cell(0, 6, f"GST: {customer_gst}", ln=True)

    pdf.ln(6)

    
    # =============================
    # Table Header
    # =============================
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(90, 8, "Description", border=1)
    pdf.cell(25, 8, "Qty", border=1, align="C")
    pdf.cell(35, 8, "Unit Price", border=1, align="R")
    pdf.cell(35, 8, "Amount", border=1, align="R", ln=True)

    # =============================
    # Table Rows
    # =============================
    pdf.set_font("Helvetica", "", 11)
    for item in items:
        amount = item["quantity"] * item["price"]
        pdf.cell(90, 8, item["name"], border=1)
        pdf.cell(25, 8, str(item["quantity"]), border=1, align="C")
        pdf.cell(35, 8, f"{item['price']:.2f}", border=1, align="R")
        pdf.cell(35, 8, f"{amount:.2f}", border=1, align="R", ln=True)

    # =============================
    # Totals Section
    # =============================
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 11)

    pdf.cell(150, 7, "Subtotal:", align="R")
    pdf.cell(40, 7, f"{currency} {subtotal:.2f}", ln=True, align="R")

    if gst_amount:
        pdf.cell(150, 7, "GST (18%):", align="R")
        pdf.cell(40, 7, f"{currency} {gst_amount:.2f}", ln=True, align="R")

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(150, 9, "Grand Total:", align="R")
    pdf.cell(40, 9, f"{currency} {grand_total:.2f}", ln=True, align="R")

    # =============================
    # Bank Details
    # =============================
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        0, 5,
        "Payment Details:\n"
        "ICICI Bank, Dahisar West\n"
        "A/C No: 123505000900\n"
        "IFSC: ICIC0001235\n"
        "PAN: AAQFC4965J"
    )

    # ---------------------------
    # End content & draw boundary
    # ---------------------------
    content_end_y = pdf.get_y()

    left_margin = 6
    right_margin = 6
    width = 210 - left_margin - right_margin
    height = content_end_y - content_start_y + 5

    # Boundary box ONLY around content
    pdf.rect(left_margin, content_start_y, width, height)

    # ---------------------------
    # Save PDF
    # ---------------------------
    pdf.output(filename)
