import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from pdf_maker import make_pdf

load_dotenv(Path(__file__).parent / ".env", override=True, encoding="utf-8-sig")

def send_email(to, subject, body, pdf, filename):
    sender = os.getenv("EMAIL_ADDRESS")
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, to, subject
    msg.set_content(body)
    msg.add_attachment(pdf, maintype="application", subtype="pdf", filename=filename)
    password = os.getenv("EMAIL_APP_PASSWORD", "").replace(" ", "")
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.starttls()
        server.login(sender, password)
        server.send_message(msg)
def email_section(cid, draft, photo, portal_no):
    to = st.text_input("Department email", key=f"to_{cid}")
    ok = st.checkbox("I have checked the email address and draft", key=f"ok_{cid}")
    if st.button("Send email", key=f"send_{cid}", disabled=not (to and ok)):
        try:
            send_email(to.strip(), f"Civic complaint #{cid}", draft,
                       make_pdf(draft, photo, portal_no), f"complaint_{cid}.pdf")
            st.success("Email sent. You can now set the status to Submitted.")
        except Exception as e:
            st.error(f"Email not sent: {e}")