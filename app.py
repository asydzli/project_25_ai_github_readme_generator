import os

import streamlit as st
from dotenv import load_dotenv
from google import genai


MODEL_NAME = "gemini-2.5-flash"
MAX_DESCRIPTION_CHARACTERS = 12000


def load_api_key() -> str | None:
    """Membaca API key Gemini dari file .env atau environment variable."""
    load_dotenv()
    return os.getenv("GEMINI_API_KEY")


def build_prompt(project_name: str, description: str, tech_stack: str, readme_style: str) -> str:
    """Menyusun prompt untuk membuat README GitHub yang lengkap."""
    return f"""
Anda adalah technical writer yang membuat README GitHub untuk portfolio programmer.

Buat README.md berdasarkan detail berikut:
- Nama project: {project_name}
- Deskripsi project: {description}
- Tech stack: {tech_stack}
- Gaya README: {readme_style}

Aturan output:
- Gunakan format Markdown.
- Sertakan sections: deskripsi, fitur, teknologi, struktur project, instalasi, cara menjalankan, konfigurasi environment, dan catatan.
- Gunakan bahasa Indonesia.
- Jangan mengarang dependency atau fitur yang tidak disebutkan.
- Buat README cocok untuk portfolio GitHub.
"""


def generate_result(api_key: str, prompt: str) -> str:
    """Mengirim prompt ke Gemini dan mengembalikan README."""
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text or ""


def main() -> None:
    st.set_page_config(page_title="AI GitHub README Generator", page_icon="AI", layout="centered")
    st.title("AI GitHub README Generator")
    st.caption("Buat README.md GitHub untuk project portfolio.")

    api_key = load_api_key()
    if not api_key:
        st.error("GEMINI_API_KEY belum ditemukan. Buat file .env dari .env.example.")
        st.stop()

    with st.sidebar:
        st.header("Pengaturan")
        readme_style = st.selectbox("Gaya README", ["Profesional", "Pemula-friendly", "Ringkas", "Detail"])
        st.info("Model: gemini-2.5-flash")

    with st.form("readme_form"):
        project_name = st.text_input("Nama project", placeholder="Contoh: AI Resume Checker")
        tech_stack = st.text_input("Tech stack", placeholder="Contoh: Python, Streamlit, google-genai, python-dotenv")
        description = st.text_area(
            "Deskripsi project dan fitur",
            height=280,
            placeholder="Jelaskan tujuan project, fitur utama, dan cara kerja singkat.",
        )
        submitted = st.form_submit_button("Buat README")

    if submitted:
        clean_name = project_name.strip()
        clean_stack = tech_stack.strip()
        clean_description = description.strip()
        if not clean_name or not clean_stack or not clean_description:
            st.warning("Lengkapi nama project, tech stack, dan deskripsi project.")
            st.stop()
        if len(clean_description) < 50:
            st.warning("Deskripsi terlalu pendek. Masukkan minimal 50 karakter.")
            st.stop()
        if len(clean_description) > MAX_DESCRIPTION_CHARACTERS:
            st.warning(f"Deskripsi terlalu panjang. Maksimal {MAX_DESCRIPTION_CHARACTERS} karakter.")
            st.stop()

        prompt = build_prompt(clean_name, clean_description, clean_stack, readme_style)
        with st.spinner("Gemini sedang membuat README..."):
            try:
                result = generate_result(api_key, prompt)
            except Exception as error:
                st.error(f"Terjadi error saat menghubungi Gemini: {error}")
                st.stop()

        if not result.strip():
            st.warning("Gemini tidak mengembalikan README. Coba lagi.")
            st.stop()

        st.subheader("README.md")
        st.markdown(result)


if __name__ == "__main__":
    main()
