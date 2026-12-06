import io
import pymupdf
import streamlit as st

st.set_page_config(page_title="Konverter JIS B5 ke A4", page_icon="📄")
st.title("📄 Bungkus PDF JIS B5 ke Kanvas A4")

ACCESS_PIN = st.secrets["ACCESS_PIN"]

def wrap_jis_b5_to_a4_vector(uploaded_bytes, scale_comp=1.0):
    src_doc = pymupdf.open(stream=uploaded_bytes, filetype="pdf")
    out_doc = pymupdf.open()

    A4_W, A4_H = 595.28, 841.89  # A4 (210 x 297 mm) dalam points
    # Kunci ke ukuran fisik JIS B5 (182 x 257 mm) dalam points
    JIS_B5_W = 515.91 * scale_comp
    JIS_B5_H = 728.50 * scale_comp

    for page_num in range(len(src_doc)):
        new_page = out_doc.new_page(width=A4_W, height=A4_H)
        offset_x = (A4_W - JIS_B5_W) / 2
        target_rect = pymupdf.Rect(
            offset_x,
            0,
            offset_x + JIS_B5_W,
            JIS_B5_H
        )
        # Tempel halaman PDF asli sebagai vektor (bukan gambar)
        new_page.show_pdf_page(target_rect, src_doc, page_num)

    output_buffer = io.BytesIO()
    out_doc.save(output_buffer, garbage=4, deflate=True)
    src_doc.close()
    out_doc.close()
    return output_buffer.getvalue()

pin_input = st.text_input("Masukkan PIN Akses", type="password")

if pin_input == ACCESS_PIN:
    uploaded_file = st.file_uploader("Upload PDF ukuran JIS B5 (hasil LaTeX)", type=["pdf"])
    scale_pct = st.slider("Skala Ukuran JIS B5 (%)", min_value=95, max_value=108, value=100, step=1)

    if uploaded_file is not None:
        with st.spinner("Menyiapkan PDF A4 vektor..."):
            processed_pdf = wrap_jis_b5_to_a4_vector(
                uploaded_file.getvalue(), scale_comp=scale_pct / 100.0
            )
            size_kb = len(processed_pdf) / 1024
            output_filename = f"A4_JISB5_{uploaded_file.name}"

        st.success(f"Siap diunduh! Ukuran file: **{size_kb:.1f} KB** (Vektor tajam)")
        st.download_button(
            label="📥 Download PDF A4",
            data=processed_pdf,
            file_name=output_filename,
            mime="application/pdf",
            use_container_width=True,
        )
elif pin_input:
    st.warning("PIN salah.")