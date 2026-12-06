import io
import smtplib
from email.message import EmailMessage
from pypdf import PdfReader, PdfWriter, Transformation
import streamlit as st

st.set_page_config(page_title="Brother B5 Email Print", page_icon="🖨️")
st.title("🖨️ Print PDF B5 ke Brother DCP-T420W")

# Ambil kredensial dari secrets
SENDER_EMAIL = st.secrets["SENDER_EMAIL"]
APP_PASSWORD = st.secrets["APP_PASSWORD"]
PRINTER_EMAIL = st.secrets["PRINTER_EMAIL"]
ACCESS_PIN = st.secrets["ACCESS_PIN"]

def wrap_b5_to_a4(uploaded_bytes):
    reader = PdfReader(io.BytesIO(uploaded_bytes))
    writer = PdfWriter()
    A4_W, A4_H = 595.28, 841.89  # A4 dalam points

    for page in reader.pages:
        b5_w = float(page.mediabox.width)
        b5_h = float(page.mediabox.height)

        new_page = writer.add_blank_page(width=A4_W, height=A4_H)
        offset_x = (A4_W - b5_w) / 2
        offset_y = A4_H - b5_h

        # Kompatibel dengan pypdf 7.0.0+
        op = Transformation().translate(tx=offset_x, ty=offset_y)
        new_page.merge_transformed_page(page, op)

    output_buffer = io.BytesIO()
    writer.write(output_buffer)
    return output_buffer.getvalue()

def send_to_printer(pdf_bytes, filename):
    msg = EmailMessage()
    msg["Subject"] = "Print B5"
    msg["From"] = SENDER_EMAIL
    msg["To"] = PRINTER_EMAIL
    msg.set_content("Auto-print B5 via A4 canvas wrapper.")
    msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(SENDER_EMAIL, APP_PASSWORD)
        smtp.send_message(msg)

# Proteksi PIN sederhana
pin_input = st.text_input("Masukkan PIN Akses", type="password")

if pin_input == ACCESS_PIN:
    uploaded_file = st.file_uploader("Upload PDF ukuran B5 (hasil LaTeX)", type=["pdf"])

    if uploaded_file is not None:
        if st.button("Proses & Langsung Print 🚀", use_container_width=True):
            with st.spinner("Mengatur kanvas A4 & mengirim ke printer..."):
                try:
                    processed_pdf = wrap_b5_to_a4(uploaded_file.read())
                    send_to_printer(processed_pdf, f"A4_wrap_{uploaded_file.name}")
                    st.success("Terkirim! Printer Brother akan otomatis mencetak di kertas B5.")
                except Exception as e:
                    st.error(f"Gagal mengirim: {e}")
elif pin_input:
    st.warning("PIN salah.")