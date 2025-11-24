from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List
from datetime import datetime
import uuid
import os

from core.config import settings
from services.pdf_service import generate_invoice_pdf
from services.email_service import send_invoice
from services.excel_service import save_to_excel

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

os.makedirs(settings.INVOICE_DIR, exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("invoice_form.html", {"request": request})

@app.post("/generate", response_class=FileResponse)
async def generate_invoice(
    request: Request,
    customer_name: str = Form(...),
    send_email: bool = Form(False),
    email: str = Form(None),
    gst: bool = Form(False),
    gst_number: str = Form(None),
    item_name: List[str] = Form(...),
    item_qty: List[int] = Form(...),
    item_price: List[float] = Form(...)
):

    # ---------------- EMAIL VALIDATION ----------------
    if send_email and not email:
        raise HTTPException(
            status_code=400,
            detail="Client email is required when email sending is enabled."
        )

    # ---------------- GST VALIDATION ----------------
    if gst and (not gst_number or gst_number.strip() == ""):
        raise HTTPException(
            status_code=400,
            detail="GST number is required when GST is applied."
        )

    # ---------------- BUILD ITEMS ----------------
    items = [
        {"name": n, "quantity": q, "price": p}
        for n, q, p in zip(item_name, item_qty, item_price)
    ]

    subtotal = sum(i["quantity"] * i["price"] for i in items)
    gst_amount = round(subtotal * 0.18, 2) if gst else 0
    grand_total = round(subtotal + gst_amount, 2)

    filename = f"invoice_{uuid.uuid4().hex[:8]}.pdf"
    pdf_path = os.path.join(settings.INVOICE_DIR, filename)

    # ---------------- PDF GENERATION ----------------
    generate_invoice_pdf(
        company=settings.COMPANY_NAME,
        company_address=settings.COMPANY_ADDRESS,
        company_gst=settings.COMPANY_GST,
        customer_name=customer_name,
        customer_gst=gst_number if gst else None,
        items=items,
        subtotal=subtotal,
        gst_amount=gst_amount,
        grand_total=grand_total,
        currency=settings.CURRENCY,
        filename=pdf_path,
        logo_path=settings.LOGO_PATH
    )

    # ---------------- EXCEL RECORD ----------------
    invoice_data = {
        "invoice_no": filename.replace(".pdf", ""),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "customer_name": customer_name,
        "customer_email": email or "",
        "gst_number": gst_number or "",
        "items": items,
    }

    save_to_excel(invoice_data, settings.EXCEL_FILE)

    # ---------------- SEND EMAIL ----------------
    if send_email:
        send_invoice(email, pdf_path)

    return FileResponse(pdf_path, media_type="application/pdf", filename=filename)
