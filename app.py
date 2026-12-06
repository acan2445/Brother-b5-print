import gc
import io
import smtplib
from email.message import EmailMessage
import pymupdf
import streamlit as st

st.set_page_config(page_title="Brother B5 Email Print", page_icon="🖨️")
st.title("🖨️ Print PDF B5 ke Brother DCP-T420W")

SENDER_EMAIL = st.secrets["SENDER_EMAIL"]
APP_PASSWORD = st.secrets["APP_PASSWORD"]
PRINTER_EMAIL = st.secrets["PRINTER_EMAIL"]
ACCESS_PIN = st.secrets["ACCESS_PIN"]

def wrap_b5_to_a4_flat(uploaded_bytes, is_grayscale=True):
    src_doc = pymupdf.open(stream=uploaded_bytes, filetype="pdf")
    out_doc = pymupdf.open()

    A4_W, A4_H = 595.28, 841.89  # A4 dalam points
    cs = pymupdf.csGRAY if is_grayscale else pymupdf.csRGB

    for page in src_doc:
        b5_rect = page.rect
        # 200 DPI + kualitas 75 cukup tajam untuk cetak dokumen dan menjaga ukuran < 15MB
        pix = page.get_pixmap(dpi=200, colorspace=cs, alpha=False)
        img_bytes = pix.tobytes("jpeg", jpg_quality=75)
        pix = None

        new_page = out_doc.new_page(width=A4_W, height=A4_H)
        offset_x = (A4_W - b5_rect.width) / 2
        target_rect = pymupdf.Rect(
            offset_x,
            0,
            offset_x + b5_rect.width,
            b5_rect.height
        )

        new_page.insert_image(target_rect, stream=img_bytes)
        img_bytes = None

    output_buffer = io.BytesIO()
    out_doc.save(output_buffer, garbage=3, deflate=True)
    src_doc.close()
    out_doc.close()
    gc.collect()
    return output_buffer.getvalue()

def send_to_printer(pdf_bytes, filename):
    msg = EmailMessage()
    msg["Subject"] = "Print B5"
    msg["From"] = SENDER_EMAIL
    msg["To"] = PRINTER_EMAIL
    msg.set_content("Auto-print B5 via flattened A4 canvas.")
    msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(SENDER_EMAIL, APP_PASSWORD)
        smtp.send_message(msg)

pin_input = st.text_input("Masukkan PIN Akses", type="password")

if pin_input == ACCESS_PIN:
    uploaded_file = st.file_uploader("Upload PDF ukuran B5 (hasil LaTeX)", type=["pdf"])
    grayscale_mode = st.checkbox("Mode Hitam-Putih / Grayscale (File jauh lebih ringan)", value=True)

    if uploaded_file is not None:
        file_key = f"{uploaded_file.name}_{uploaded_file.size}_{grayscale_mode}"
        if st.session_state.get("last_file_key") != file_key:
            with st.spinner("Memproses & mengompres PDF B5 ke kanvas A4..."):
                st.session_state["processed_pdf"] = wrap_b5_to_a4_flat(
                    uploaded_file.getvalue(), is_grayscale=grayscale_mode
                )
                st.session_state["last_file_key"] = file_key

        processed_pdf = st.session_state["processed_pdf"]
        size_mb = len(processed_pdf) / (1024 * 1024)
        output_filename = f"A4_ready_{uploaded_file.name}"

        st.info(f"Ukuran file siap kirim: **{size_mb:.2f} MB** (Batas maksimal Brother: 20 MB)")

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="📥 Download File A4",
                data=processed_pdf,
                file_name=output_filename,
                mime="application/pdf",
                use_container_width=True,
            )

        with col2:
            if st.button("🚀 Langsung Print", use_container_width=True, disabled=(size_mb > 19.5)):
                with st.spinner("Mengirim ke printer Brother..."):
                    try:
                        send_to_printer(processed_pdf, output_filename)
                        st.success("Terkirim! Printer akan segera mencetak di kertas B5.")
                    except Exception as e:
                        st.error(f"Gagal mengirim: {e}")
elif pin_input:
    st.warning("PIN salah.")