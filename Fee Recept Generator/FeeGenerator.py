import os
import calendar
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry   # <-- NEW

# --------------------------------------------
# AUTOCOMPLETE COMBOBOX FOR MONTH SELECTION
# --------------------------------------------
class AutocompleteCombobox(ttk.Combobox):
    def set_completion_list(self, completion_list):
        self._completion_list = sorted(completion_list, key=str.lower)
        self['values'] = self._completion_list
        self.bind('<KeyRelease>', self._handle_keyrelease)

    def _handle_keyrelease(self, event):
        typed = self.get().lower()
        if typed == "":
            self['values'] = self._completion_list
            return

        filtered = [m for m in self._completion_list if typed in m.lower()]
        self['values'] = filtered
        if filtered:
            self.event_generate('<Down>')


# -----------------------------
# AUTO RECEIPT NUMBER USING INITIALS
# -----------------------------
def generate_receipt_number(student_name, month):
    prefix = student_name.replace(" ", "").upper()[:3]
    month_num = list(calendar.month_name).index(month)
    month_str = f"{month_num:02d}"
    year = datetime.now().year

    base = f"{prefix}-{year}-{month_str}-"

    count = 1
    folder = student_name.replace(" ", "_")
    if not os.path.exists(folder):
        os.makedirs(folder)

    while True:
        receipt_no = f"{base}{count:03d}"
        filename = os.path.join(folder, f"{receipt_no}.pdf")
        if not os.path.exists(filename):
            return receipt_no
        count += 1


# -----------------------------
# CREATE PDF RECEIPT
# -----------------------------
def create_receipt(student_name, month, fee_amount, payment_date):

    # Month service period
    month_num = list(calendar.month_name).index(month)
    year = datetime.now().year
    start_date = f"1 {month} {year}"
    end_date = f"{calendar.monthrange(year, month_num)[1]} {month} {year}"
    service_period = f"{start_date} – {end_date}"

    # Receipt number
    receipt_no = generate_receipt_number(student_name, month)

    # Folder per student
    folder = student_name.replace(" ", "_")
    if not os.path.exists(folder):
        os.makedirs(folder)

    file_path = os.path.join(folder, f"{receipt_no}.pdf")

    # PDF setup
    doc = SimpleDocTemplate(file_path, pagesize=A4,
                            rightMargin=30, leftMargin=30, topMargin=20, bottomMargin=20)
    elements = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        name="CenterTitle", alignment=1, fontSize=18, spaceAfter=8, leading=22, bold=True
    )
    subtitle_style = ParagraphStyle(
        name="Subtitle", alignment=1, fontSize=11, spaceAfter=6
    )
    cert_style = ParagraphStyle(
        name="Cert", alignment=1, fontSize=11, spaceAfter=12, leading=16
    )
    receipt_heading = ParagraphStyle(
        name="ReceiptHead", alignment=1, fontSize=15, spaceAfter=10, leading=20
    )

    # -----------------------------------
    # TOP-RIGHT DATE
    # -----------------------------------
    today = datetime.now().strftime("%d-%m-%Y")
    date_paragraph = Paragraph(
        f"<para align='right'>{today}</para>",
        ParagraphStyle(name="dateStyle", alignment=2, fontSize=10)
    )
    elements.append(date_paragraph)
    elements.append(Spacer(1, 5))

    # -----------------------------------
    # LOGO
    # -----------------------------------
    logo = None
    for img in ["logo.png", "logo.jpg"]:
        if os.path.exists(img):
            logo = Image(img)
            logo.drawHeight = 40 * mm
            logo.drawWidth = 40 * mm
            elements.append(logo)
            elements.append(Spacer(1, 5))
            break

    # -----------------------------------
    # STUDIO HEADINGS
    # -----------------------------------
    studio_name = "Yoga Bindu"
    studio_address = "Akkamahadevi Samaja, Kumara Park - West, Bangalore"
    studio_phone = "Phone: +91-9845553155"
    studio_email = "Email: veenasriman@gmail.com"

    # elements.append(Paragraph(f"<b>{studio_name}</b>", title_style))
    elements.append(Paragraph(studio_address, subtitle_style))
    elements.append(Paragraph(studio_phone, subtitle_style))
    elements.append(Paragraph(studio_email, subtitle_style))
    elements.append(Spacer(1, 12))

    # Main heading
    elements.append(Paragraph("<b>FEE RECEIPT</b>", receipt_heading))

    # Certification line
    elements.append(Paragraph(
        "This is to certify that the following payment has been received for the stated service period.",
        cert_style
    ))

    # -----------------------------------
    # PAYMENT TABLE
    # -----------------------------------
    data = [
        ["Receipt No:", receipt_no],
        ["Student Name:", student_name],
        ["Month:", month],
        ["Service Period:", service_period],
        ["Amount Paid:", f"INR {fee_amount}"],
    ]

    # add payment date if provided
    if payment_date:
        data.append(["Payment Date:", payment_date])

    table = Table(data, colWidths=[110, 300])
    table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 1, colors.black),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 11),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    elements.append(table)
    elements.append(Spacer(1, 20))

    # -----------------------------------
    # SIGNATURE
    # -----------------------------------
    signature_path = None
    for f in ["signature.png", "signature.jpg"]:
        if os.path.exists(f):
            signature_path = f
            break

    if signature_path:
        sig = Image(signature_path)
        sig.drawHeight = 20 * mm   # You can adjust this
        sig.drawWidth = 40 * mm
        sig.hAlign = "RIGHT"       # <-- stays right aligned

        # Create a right-aligned table with ONE column
        sig_block = Table(
            [[sig],
            [Paragraph("<b>Authorized Signature</b>",
                        ParagraphStyle(name="sigText", alignment=2))]],
            colWidths=[450]   # Page width area for right alignment
        )

        sig_block.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        elements.append(Spacer(1, 20))
        elements.append(sig_block)
        elements.append(Spacer(1, 20))

    # Footer note
    '''elements.append(
        Paragraph(
            "<i>This is a computer-generated receipt and does not require a physical stamp.</i>",
            ParagraphStyle(name="footer", alignment=1, fontSize=9)
        )
    )
    '''

    doc.build(elements)
    return file_path


# -----------------------------
# GUI
# -----------------------------
def submit():
    name = name_entry.get().strip()
    month = month_combobox.get().strip()
    fee = fee_entry.get().strip()
    payment_date = payment_date_entry.get().strip()

    if not name or not month or not fee:
        messagebox.showerror("Error", "Please fill Student Name, Month, and Fee.")
        return

    try:
        fee = float(fee)
    except:
        messagebox.showerror("Error", "Fee amount must be a number.")
        return

    file_path = create_receipt(name, month, fee, payment_date)
    messagebox.showinfo("Success", f"Receipt generated:\n{file_path}")


# ===========================
# TKINTER UI
# ===========================
root = tk.Tk()
root.title("Yoga Bindu – Monthly Receipt Generator")
root.geometry("420x380")

tk.Label(root, text="Student Name:", font=("Arial", 11)).pack(pady=5)
name_entry = tk.Entry(root, width=40)
name_entry.pack()

tk.Label(root, text="Select Month:", font=("Arial", 11)).pack(pady=5)

months = list(calendar.month_name)[1:]

month_combobox = AutocompleteCombobox(root, width=37)
month_combobox.set_completion_list(months)
month_combobox.pack()

tk.Label(root, text="Fee Amount (INR):", font=("Arial", 11)).pack(pady=5)
fee_entry = tk.Entry(root, width=40)
fee_entry.insert(0, "700")
fee_entry.pack()

tk.Label(root, text="Payment Date (optional):", font=("Arial", 11)).pack(pady=5)
payment_date_entry = DateEntry(root, width=37, date_pattern="dd-mm-yyyy")
payment_date_entry.pack()

tk.Button(root, text="Generate Receipt", command=submit, width=20,
          bg="green", fg="white").pack(pady=20)

root.mainloop()
