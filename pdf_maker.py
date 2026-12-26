from io import BytesIO
from fpdf import FPDF

def make_pdf(draft, photo=None, portal_no=""):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    if portal_no:
        draft = f"Portal Complaint No: {portal_no}\n\n{draft}"
    text = draft.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 7, text)
    if photo:
        pdf.ln(6)
        pdf.image(BytesIO(photo), w=150, h=100, keep_aspect_ratio=True)
    return bytes(pdf.output())