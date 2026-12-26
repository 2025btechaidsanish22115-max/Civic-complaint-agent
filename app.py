import streamlit as st
from datetime import date
from agent import analyze_photo
from emailer import email_section
from departments import DEPARTMENTS
from database import (
    STATUSES, save_complaint, get_complaints, update_status,
    get_portal_no, save_portal_no, save_photo, get_photo,
)
from pdf_maker import make_pdf

st.set_page_config(page_title="Civic Complaint Agent", page_icon="🏙️")

st.markdown("""
<style>
.stApp {
    background-color: #E8F1EF;
    background-image:
        linear-gradient(rgba(15, 94, 89, 0.07) 1px, transparent 1px),
        linear-gradient(90deg, rgba(15, 94, 89, 0.07) 1px, transparent 1px),
        linear-gradient(160deg, #F4FAF9, #DCEBE8);
    background-size: 32px 32px, 32px 32px, 100% 100%;
    background-attachment: fixed;
    color: #17302E;
}
[data-testid="stHeader"] { background: transparent; }
.block-container {
    background: white;
    border-radius: 16px;
    padding: 2.5rem;
    margin-top: 3rem;
    margin-bottom: 2rem;
    box-shadow: 0 8px 30px rgba(15, 94, 89, 0.12);
}
.hero {
    background: #0F5E59;
    padding: 28px 32px;
    border-radius: 12px;
    border-bottom: 6px solid #F2B705;
    margin-bottom: 20px;
}
.hero h1 { color: white; margin: 0; padding: 0; font-size: 2.2rem; }
.hero p { color: white; margin: 8px 0 0; font-size: 1.05rem; }
.stButton button, .stDownloadButton button {
    background: #0F5E59;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 24px;
    font-weight: 600;
}
.stButton button:hover, .stDownloadButton button:hover { background: #0B4642; color: white; }
</style>

<div class="hero">
    <h1>Civic Complaint Agent</h1>
    <p>Report civic issues with a photo and get a ready-to-submit complaint.</p>
</div>
""", unsafe_allow_html=True)

photo = st.file_uploader("Upload a photo of the issue", type=["jpg", "jpeg", "png"])
location = st.text_input("Location (area, landmark, city)")

if photo:
    st.image(photo)

if st.button("Analyze Issue"):
    if not photo or not location:
        st.warning("Please provide both a photo and a location.")
    else:
        with st.spinner("Analyzing the photo..."):
            try:
                result = analyze_photo(photo.getvalue(), photo.type)
                department = DEPARTMENTS.get(result["type"], DEPARTMENTS["other"])
                st.session_state["result"] = result
                st.session_state["photo"] = photo.getvalue()
                st.session_state["draft"] = f"""To,
The Officer-in-Charge,
{department}

Subject: Complaint regarding {result["type"]} issue at {location}

Respected Sir/Madam,

I would like to bring to your attention an issue at {location}. {result["description"]}

Severity: {result["severity"].title()}

I request you to kindly look into this matter and resolve it at the earliest.

Thank you.

Yours sincerely,
[Your Name]
[Contact Number]"""
            except Exception as e:
                st.error(f"Something went wrong: {e}")

if "result" in st.session_state:
    result = st.session_state["result"]
    st.write("**Issue Type:**", result["type"].title())
    st.write("**Severity:**", result["severity"].title())
    st.text_area("Complaint Draft (editable)", key="draft", height=420)

    if st.button("Save Complaint"):
        save_complaint(st.session_state["draft"])
        save_photo(st.session_state.get("photo"))
        st.success("Complaint saved successfully.")

st.header("My Complaints")

for cid, created, draft, status in get_complaints():
    days = (date.today() - date.fromisoformat(created)).days
    overdue = status == "Submitted" and days >= 7
    portal_no = get_portal_no(cid) or ""
    label = f"#{cid} | {created} | {status}" + (" | Follow-up due" if overdue else "")

    with st.expander(label):
        st.text(draft)
        st.download_button(
            "Download PDF",
            data=make_pdf(draft, get_photo(cid), portal_no),
            file_name=f"complaint_{cid}.pdf",
            mime="application/pdf",
            key=f"pdf_{cid}",
        )
        email_section(cid, draft, get_photo(cid), portal_no)

        number = st.text_input("Portal complaint number", value=portal_no, key=f"portal_{cid}")
        if st.button("Save number", key=f"save_no_{cid}"):
            save_portal_no(cid, number.strip())
            st.rerun()

        new_status = st.selectbox(
            "Status", STATUSES, index=STATUSES.index(status), key=f"status_{cid}"
        )
        if new_status != status:
            update_status(cid, new_status)
            st.rerun()

        if overdue:
            ref = f" (Ref. No. {portal_no})" if portal_no else ""
            st.warning(f"This complaint has been open for {days} days.")
            st.code(f"""Subject: Follow-up on complaint dated {created}{ref}

Respected Sir/Madam,

My complaint dated {created}{ref} is still unresolved. I request you to kindly take action at the earliest.

Thank you.""", language=None)