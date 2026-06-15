import io
import re

import qrcode
import streamlit as st
from PIL import Image

st.set_page_config(page_title="AI QR Generator", page_icon="🤖", layout="centered")

st.title("🤖 AI QR Code Generator")
st.write("Generate QR codes using natural language commands.")

if "history" not in st.session_state:
    st.session_state.history = []

prompt = st.text_input(
    "Enter your request",
    placeholder="Generate a QR for my GitHub profile https://github.com/username",
)

col1, col2 = st.columns(2)
with col1:
    fill_color = st.color_picker("QR color", "#000000")
with col2:
    back_color = st.color_picker("Background color", "#FFFFFF")


def process_request(text: str) -> str:
    text = text.strip()

    # Full URL
    url_match = re.search(r"https?://\S+", text)
    if url_match:
        return url_match.group().rstrip(".,)")

    # Social profiles without https
    social_patterns = [
        (r"github\.com/[\w.-]+", "https://{}"),
        (r"linkedin\.com/in/[\w.-]+", "https://{}"),
        (r"instagram\.com/[\w.-]+", "https://{}"),
    ]
    for pattern, template in social_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return template.format(match.group())

    # Wi-Fi: "wifi ssid password mypass" or "ssid: X password: Y"
    if "wifi" in text.lower() or "wi-fi" in text.lower():
        ssid_match = re.search(r"ssid[:\s]+([^\s,]+)", text, re.IGNORECASE)
        pass_match = re.search(r"pass(?:word)?[:\s]+([^\s,]+)", text, re.IGNORECASE)
        if ssid_match:
            ssid = ssid_match.group(1)
            password = pass_match.group(1) if pass_match else ""
            return f"WIFI:T:WPA;S:{ssid};P:{password};;"

    # Email
    if "email" in text.lower() or "@" in text:
        email_match = re.search(r"[\w.-]+@[\w.-]+\.\w+", text)
        if email_match:
            return f"mailto:{email_match.group()}"

    # Phone number (10 digits)
    phone_match = re.search(r"\b\d{10}\b", text)
    if phone_match:
        return f"tel:{phone_match.group()}"
        

    return text


def make_qr_image(content: str, fill: str, back: str) -> Image.Image:
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(content)
    qr.make(fit=True)
    return qr.make_image(fill_color=fill, back_color=back)


if st.button("Generate QR", type="primary"):
    if not prompt:
        st.warning("Please enter a request first.")
    else:
        qr_content = process_request(prompt)
        qr_image = make_qr_image(qr_content, fill_color, back_color)

        buffer = io.BytesIO()
        qr_image.save(buffer, format="PNG")
        png_bytes = buffer.getvalue()

        st.session_state.history.insert(0, {"prompt": prompt, "content": qr_content})
        st.session_state.history = st.session_state.history[:10]

        st.success("QR Code generated successfully!")
        st.write("QR Content:")
        st.code(qr_content)
        st.image(png_bytes, caption="Your QR Code")
        st.download_button(
            "Download QR Code",
            data=png_bytes,
            file_name="qr_code.png",
            mime="image/png",
        )

with st.expander("Example inputs"):
    st.markdown(
        """
        - `Generate a QR for https://github.com/manasa`
        - `Create QR for my email manasa@gmail.com`
        - `Generate QR for 9876543210`
        - `Hello, welcome to my portfolio`
        - `WiFi ssid MyNetwork password secret123`
        """
    )

if st.session_state.history:
    st.subheader("Recent generations")
    for item in st.session_state.history:
        st.markdown(f"**{item['prompt']}** → `{item['content']}`")
