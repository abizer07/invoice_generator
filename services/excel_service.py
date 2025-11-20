import os
from datetime import datetime
from openpyxl import Workbook, load_workbook


def save_to_excel(invoice_data):
    excel_file = "invoices.xlsx"

    # Create file with headers if it doesn’t exist
    if not os.path.exists(excel_file):
        wb = Workbook()
        ws = wb.active
        ws.title = "Invoices"
        ws.append([
            "Invoice No",
            "Date",
            "Customer Name",
            "Customer Email",
            "Item Name",
            "Quantity",
            "Price",
            "Total"
        ])
    else:
        wb = load_workbook(excel_file)
        ws = wb.active

    # Default values if not present
    invoice_no = invoice_data.get("invoice_no", f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}")
    date = invoice_data.get("date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    customer_name = invoice_data.get("customer_name", "")
    customer_email = invoice_data.get("customer_email", "")

    # Add each item as a new row
    for item in invoice_data["items"]:
        ws.append([
            invoice_no,
            date,
            customer_name,
            customer_email,
            item["name"],
            item["quantity"],
            item["price"],
            item["quantity"] * item["price"],
        ])

    wb.save(excel_file)
    return excel_file
