import streamlit as st
import time
from translations import TRANSLATIONS

# --- State and Language Initialization ---

# Initialize session state for history, persistent output, and UI language
if 'history' not in st.session_state:
    st.session_state.history = []
if 'last_generation' not in st.session_state:
    st.session_state.last_generation = None
if 'ui_lang' not in st.session_state:
    st.session_state.ui_lang = 'en'

# Language selector in the top right
LANG_MAP = {'EN': 'en', 'FI': 'fi', 'SV': 'sv'}
LANG_OPTIONS = list(LANG_MAP.keys())

_, col_lang = st.columns([0.85, 0.15])
with col_lang:
    selected_lang_key = st.radio(
        "Language", 
        LANG_OPTIONS, 
        horizontal=True, 
        label_visibility="collapsed", 
        key="lang_radio"
    )
    st.session_state.ui_lang = LANG_MAP[selected_lang_key]

# Get the translation dictionary for the selected language
t = TRANSLATIONS[st.session_state.ui_lang]

# --- Page Configuration (must be after getting t) ---
st.set_page_config(
    layout="wide",
    page_title=t["page_title"]
)

# --- Sidebar ---
with st.sidebar:
    st.header(t["settings_header"])
    sme_url = st.text_input(t["sme_url_label"])
    target_geo = st.selectbox(t["target_geo_label"], ["Finland", "Germany", "UK"])
    language = st.selectbox(t["language_label"], ["Finnish", "English", "German"])
    brand_tone = st.slider(t["brand_tone_label"], 0, 100, 50)

    with st.expander(t["history_expander"]):
        for item in reversed(st.session_state.history):
            st.write(item)

# --- Main Page Content ---
st.title(t["main_title"])
st.subheader(t["subheader"])

# Trigger button
analyze_button = st.button(t["analyze_button"], use_container_width=True)

if analyze_button:
    with st.status(t["status_init"]) as status:
        time.sleep(1)
        status.write(t["status_step1"])
        time.sleep(1)
        status.write(t["status_step2"])
        time.sleep(1)
        status.write(t["status_step3"])
        status.update(label=t["status_complete"], state="complete")

    # Store data for persistent output
    st.session_state.last_generation = {
        "sme_url": sme_url,
        "target_geo": target_geo,
        "language": language
    }
    # Add to history
    if sme_url:
        st.session_state.history.append(f'{t["history_campaign_for"]} {sme_url}')


# --- Output Display (reads from session state) ---
if st.session_state.last_generation:
    gen_data = st.session_state.last_generation
    
    col1, col2 = st.columns(2)

    with col1:
        st.header(t["output_header_dna"])
        st.markdown("""
        **Primary Colors:**
        - `#2E3A87` (Dominant)
        - `#FFFFFF` (Background)
        - `#F2B705` (Accent)

        **Typography:**
        - **Headings:** 'Montserrat', Bold
        - **Body:** 'Lato', Regular

        **Visual Identity Analysis:**
        The brand projects a professional and trustworthy image through its use of a dominant blue. The yellow accent adds a touch of innovation and energy. The typography is modern and highly readable, suggesting clarity and user-friendliness.
        """)

    with col2:
        st.header(t["output_header_content"])
        
        # Mock content based on selections from the generation run
        if gen_data["target_geo"] == "Finland" and gen_data["language"] == "Finnish":
            content = """
            #### **Löydä Kasvupotentiaalisi Suomessa**

            **Otsikko (SEO-optimoitu):** *Paras [Toimialasi] Ratkaisu Suomessa | [Yrityksesi Nimi]*

            **Some-julkaisu (LinkedIn):**
            Oletko valmis valloittamaan Suomen markkinat? 🇫🇮 Meidän innovatiivinen ratkaisumme auttaa yritystäsi saavuttamaan paikalliset asiakkaat tehokkaasti. Tutustu, miten voimme kiihdyttää kasvuasi. #Suomi #B2B #Markkinointi #Kasvu
            """
        elif gen_data["target_geo"] == "Germany" and gen_data["language"] == "German":
            content = """
            #### **Erschließen Sie Ihr Wachstumspotenzial in Deutschland**

            **Titel (SEO-optimiert):** *Die beste [Ihre Branche] Lösung in Deutschland | [Ihr Firmenname]*

            **Social-Media-Post (LinkedIn):**
            Bereit, den deutschen Markt zu erobern? 🇩🇪 Unsere innovative Lösung hilft Ihrem Unternehmen, lokale Kunden effektiv zu erreichen. Entdecken Sie, wie wir Ihr Wachstum beschleunigen können. #Deutschland #B2B #Marketing #Wachstum
            """
        else: # Default to UK/English
            content = """
            #### **Unlock Your Growth Potential in the UK**

            **Headline (SEO-Optimized):** *The Best [Your Industry] Solution in the UK | [Your Company Name]*

            **Social Media Post (LinkedIn):**
            Ready to conquer the UK market? 🇬🇧 Our innovative solution helps your business effectively reach local customers. Discover how we can accelerate your growth. #UK #B2B #Marketing #Growth
            """

        st.markdown(
            f"""
            <div style="background-color: #262730; color: #FFFFFF; border-radius: 10px; padding: 20px; border: 1px solid #444;">
            {content}
            </div>
            """,
            unsafe_allow_html=True
        )
