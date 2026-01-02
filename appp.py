import streamlit as st
import os
import time
import tempfile
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Image Intelligence",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        text-align: center;
        font-size: 1rem;
        color: #b0b0b0;
        margin-bottom: 2rem;
    }
    .section-card {
        background-color: #111827;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid #1f2937;
    }
    .section-title {
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 0.8rem;
    }
    .status {
        font-size: 0.9rem;
        color: #9ca3af;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown('<div class="main-title">Unified AI Image & Geolocation Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Automated visual analysis • Context extraction • Geospatial inference</div>', unsafe_allow_html=True)

# ---------------- CORE LOGIC ----------------
def run_analysis(image_path, status_placeholder):
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 30)

    results = {
        "description": "No data retrieved.",
        "coordinates": "Coordinates not found.",
        "location_context": "No context available."
    }

    try:
        status_placeholder.info("Phase 1/2: Analyzing image content")
        driver.get("https://aiimagechecker.net/imagedetect")

        upload = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        upload.send_keys(image_path)

        desc_element = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "div.whitespace-pre-wrap.font-mono"))
        )
        time.sleep(3)
        results["description"] = desc_element.text

        status_placeholder.info("Phase 2/2: Estimating geolocation")
        driver.get("https://aiimagechecker.net/geospy")

        upload = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        upload.send_keys(image_path)

        loc_css = "div.bg-gray-50.rounded-lg.p-4.space-y-3"
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, loc_css)))
        time.sleep(5)

        try:
            coord_element = driver.find_element(By.XPATH, "//*[contains(text(), 'Coordinates')]/..")
            results["coordinates"] = coord_element.text
        except:
            pass

        try:
            results["location_context"] = driver.find_element(By.CSS_SELECTOR, loc_css).text
        except:
            pass

    finally:
        driver.quit()

    status_placeholder.success("Analysis completed successfully")
    return results

# ---------------- UI LAYOUT ----------------
left_col, right_col = st.columns([1, 1.4], gap="large")

with left_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Input Image</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload an image from your system",
        type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded_file:
        st.image(uploaded_file, use_column_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Execution Control</div>', unsafe_allow_html=True)

    run_btn = st.button("Run Intelligence Analysis", use_container_width=True)

    status_box = st.empty()
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- PROCESSING ----------------
if uploaded_file and run_btn:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(uploaded_file.read())
        temp_path = tmp.name

    with st.spinner("Running automated intelligence pipeline..."):
        results = run_analysis(temp_path, status_box)

    os.remove(temp_path)

    st.markdown("---")
    st.markdown("## Intelligence Report")

    with st.expander("Image Description & Visual Analysis", expanded=True):
        st.text_area("", results["description"], height=250)

    with st.expander("Geolocation & Environmental Intelligence", expanded=True):
        st.markdown("**Estimated Coordinates**")
        st.code(results["coordinates"])
        st.text_area("Contextual Signals", results["location_context"], height=300)
