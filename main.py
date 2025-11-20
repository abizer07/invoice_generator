from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from services.email_service import send_invoice
from services.pdf_service import generate_invoice_pdf
from openpyxl import Workbook, load_workbook
from datetime import datetime
import uuid, os

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ---------- MODELS ----------
class InvoiceItem(BaseModel):
    name: str
    quantity: int
    price: float


class InvoiceData(BaseModel):
    customer_name: str
    email: str | None = None
    items: list[InvoiceItem]
    gst: bool = False
    gst_number: str | None = None
    send_email: bool = False


# ---------- HELPER FUNCTION ----------
def save_to_excel(invoice_data):
    excel_file = "invoices.xlsx"

    if not os.path.exists(excel_file):
        wb = Workbook()
        ws = wb.active
        ws.title = "Invoices"
        ws.append([
            "Invoice No",
            "Date",
            "Customer Name",
            "Customer Email",
            "GST Number",
            "Item Name",
            "Quantity",
            "Price",
            "Total"
        ])
    else:
        wb = load_workbook(excel_file)
        ws = wb.active

    invoice_no = invoice_data.get("invoice_no", f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}")
    date = invoice_data.get("date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    for item in invoice_data["items"]:
        ws.append([
            invoice_no,
            date,
            invoice_data.get("customer_name", ""),
            invoice_data.get("customer_email", ""),
            invoice_data.get("gst_number", ""),
            item["name"],
            item["quantity"],
            item["price"],
            item["quantity"] * item["price"],
        ])

    wb.save(excel_file)
    print(f"✅ Invoice data written to {excel_file}")


# ---------- ROUTES ----------
@app.get("/", response_class=HTMLResponse)
async def form_page(request: Request):
    return templates.TemplateResponse("invoice_form.html", {"request": request})


@app.post("/generate", response_class=FileResponse)
async def generate_invoice(
    request: Request,
    customer_name: str = Form(...),
    email: str = Form(None),
    gst: bool = Form(False),
    gst_number: str = Form(None),
    send_email: bool = Form(False),
    item_name: list[str] = Form(...),
    item_qty: list[int] = Form(...),
    item_price: list[float] = Form(...),
):
    # 🧾 Validations
    if gst and not gst_number:
        raise HTTPException(status_code=400, detail="GST number is required when GST is checked.")

    if send_email and not email:
        raise HTTPException(status_code=400, detail="Email address is required when 'Send Email' is checked.")

    # Build invoice items
    items = [{"name": n, "quantity": q, "price": p} for n, q, p in zip(item_name, item_qty, item_price)]
    total = sum(i["quantity"] * i["price"] for i in items)
    gst_amount = total * 0.18 if gst else 0
    grand_total = total + gst_amount

    os.makedirs("invoices", exist_ok=True)
    filename = f"invoice_{uuid.uuid4().hex[:8]}.pdf"
    pdf_path = os.path.join("invoices", filename)

    # Generate PDF
    generate_invoice_pdf(customer_name, items, total, gst_amount, grand_total, pdf_path)

    # Save to Excel
    invoice_data = {
        "invoice_no": filename.split(".")[0],
        "date": datetime.now().strftime("%Y-%m-%d"),
        "customer_name": customer_name,
        "customer_email": email or "",
        "gst_number": gst_number or "",
        "items": items
    }
    save_to_excel(invoice_data)

    # Send Email if checkbox selected
    if send_email and email:
        print(f"📧 Sending simulated email to {email}...")
        send_invoice(email, pdf_path)

    # Return PDF to download
    return FileResponse(pdf_path, media_type="application/pdf", filename=filename)
