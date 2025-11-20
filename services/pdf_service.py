from fpdf import FPDF

def generate_invoice_pdf(customer_name, items, total, gst, grand_total, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, "INVOICE", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 10, f"Customer: {customer_name}", ln=True)
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(80, 10, "Item")
    pdf.cell(30, 10, "Qty", align="C")
    pdf.cell(40, 10, "Price", align="C")
    pdf.cell(40, 10, "Total", align="C", ln=True)
    pdf.set_font("Helvetica", "", 12)

    for item in items:
        pdf.cell(80, 10, item["name"])
        pdf.cell(30, 10, str(item["quantity"]), align="C")
        pdf.cell(40, 10, f"{item['price']:.2f}", align="C")
        pdf.cell(40, 10, f"{item['quantity'] * item['price']:.2f}", align="C", ln=True)

    pdf.ln(5)
    pdf.cell(0, 10, f"Subtotal: Rs. {total:.2f}", ln=True)
    if gst:
        pdf.cell(0, 10, f"GST (18%): Rs. {gst:.2f}", ln=True)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, f"Grand Total: Rs. {grand_total:.2f}", ln=True)

    pdf.output(filename)
