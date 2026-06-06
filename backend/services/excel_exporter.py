import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

def export_to_excel(analyses: list, output_path: str = "vat_report.xlsx"):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "VAT Analysis"

    # Header styling
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    error_fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
    ok_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")

    # Headers
    headers = [
        "Filename", "Invoice #", "Supplier", "Date",
        "Subtotal (AED)", "VAT (AED)", "Total (AED)",
        "VAT %", "TRN Present", "TRN Number", "Errors"
    ]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # Data rows
    for row, item in enumerate(analyses, 2):
        data = item["analysis"]
        errors = data.get("errors", [])
        has_errors = len(errors) > 0

        values = [
            item["filename"],
            data.get("invoice_number", "N/A"),
            data.get("supplier_name", "N/A"),
            data.get("invoice_date", "N/A"),
            data.get("subtotal", "N/A"),
            data.get("vat_amount", "N/A"),
            data.get("total", "N/A"),
            f"{data.get('vat_percentage', 'N/A')}%",
            "Yes" if data.get("trn_present") else "No",
            data.get("trn_number", "N/A"),
            ", ".join(errors) if errors else "None"
        ]

        for col, value in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=value)
            cell.alignment = Alignment(horizontal="left")

        # highlight error rows red, clean rows green
        fill = error_fill if has_errors else ok_fill
        for col in range(1, len(headers) + 1):
            ws.cell(row=row, column=col).fill = fill

    # Auto-fit column widths
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20

    wb.save(output_path)
    return output_path