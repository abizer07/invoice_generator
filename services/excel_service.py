import os
from openpyxl import Workbook, load_workbook
from datetime import datetime

def save_to_excel(invoice_data, excel_file="invoices.xlsx"):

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
            "Total",
        ])
    else:
        wb = load_workbook(excel_file)
        ws = wb.active

    for item in invoice_data["items"]:
        ws.append([
            invoice_data["invoice_no"],
            invoice_data["date"],
            invoice_data["customer_name"],
            invoice_data["customer_email"],
            invoice_data["gst_number"],
            item["name"],
            item["quantity"],
            item["price"],
            item["quantity"] * item["price"],
        ])

    wb.save(excel_file)
    return excel_file
