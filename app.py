import streamlit as st
import time
import datetime
from translations import TRANSLATIONS

# --- State and Language Initialization ---

# Initialize session state for history, persistent output, and UI language
if 'history' not in st.session_state:
    st.session_state.history = {}
if 'last_generation' not in st.session_state:
    st.session_state.last_generation = None
if 'ui_lang' not in st.session_state:
    st.session_state.ui_lang = 'en'

# Language selector in the top right
LANG_MAP = {'EN': 'en', 'FI': 'fi', 'SV': 'sv'}
LANG_OPTIONS = list(LANG_MAP.keys())

_, col_lang = st.columns([0.8, 0.2])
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
    language = st.selectbox(t["language_label"], ["Finnish", "English", "German", "Spanish", "French", "Italian"])
    brand_tone = st.slider(t["brand_tone_label"], 0, 100, 50)

    with st.expander(t["history_expander"], expanded=True):
        if not st.session_state.history:
            st.write(t["history_empty"])
        else:
            for url, generations in st.session_state.history.items():
                with st.expander(url):
                    for i, gen_data in enumerate(generations):
                        button_label = f"{t['view_button_label']} ({gen_data['timestamp']})"
                        if st.button(button_label, key=f"history_{url}_{i}", use_container_width=True):
                            st.session_state.last_generation = gen_data
                            st.rerun()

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

    # --- Generate Content and Data ---
    if target_geo == "Finland" and language == "Finnish":
        content = "#### **Löydä Kasvupotentiaalisi Suomessa**\n\n**Otsikko (SEO-optimoitu):** *Paras [Toimialasi] Ratkaisu Suomessa | [Yrityksesi Nimi]*\n\n**Some-julkaisu (LinkedIn):**\nOletko valmis valloittamaan Suomen markkinat? 🇫🇮 Meidän innovatiivinen ratkaisumme auttaa yritystäsi saavuttamaan paikalliset asiakkaat tehokkaasti. Tutustu, miten voimme kiihdyttää kasvuasi. #Suomi #B2B #Markkinointi #Kasvu"
    elif target_geo == "Germany" and language == "German":
        content = "#### **Erschließen Sie Ihr Wachstumspotenzial in Deutschland**\n\n**Titel (SEO-optimiert):** *Die beste [Ihre Branche] Lösung in Deutschland | [Ihr Firmenname]*\n\n**Social-Media-Post (LinkedIn):**\nBereit, den deutschen Markt zu erobern? 🇩🇪 Unsere innovative Lösung hilft Ihrem Unternehmen, lokale Kunden effektiv zu erreichen. Entdecken Sie, wie wir Ihr Wachstum beschleunigen können. #Deutschland #B2B #Marketing #Wachstum"
    else: # Default to UK/English
        content = "#### **Unlock Your Growth Potential in the UK**\n\n**Headline (SEO-Optimized):** *The Best [Your Industry] Solution in the UK | [Your Company Name]*\n\n**Social Media Post (LinkedIn):**\nReady to conquer the UK market? 🇬🇧 Our innovative solution helps your business effectively reach local customers. Discover how we can accelerate your growth. #UK #B2B #Marketing #Growth"

    generation_data = {
        "sme_url": sme_url,
        "target_geo": target_geo,
        "language": language,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "content": content,
        "alignment": "98%",
        "seo_score": "92/100",
        "engagement": "+45%"
    }
    st.session_state.last_generation = generation_data

    # --- Add to History ---
    history_key = sme_url if sme_url else t["history_untitled"]
    if history_key not in st.session_state.history:
        st.session_state.history[history_key] = []
    st.session_state.history[history_key].insert(0, generation_data)


# --- Output Display (reads from session state) ---
if st.session_state.last_generation:
    gen_data = st.session_state.last_generation
    
    # --- Metric Cards ---
    m1, m2, m3 = st.columns(3)
    m1.metric(label=t["metric_alignment_label"], value=gen_data["alignment"])
    m2.metric(label=t["metric_seo_label"], value=gen_data["seo_score"])
    m3.metric(label=t["metric_engagement_label"], value=gen_data["engagement"])

    st.write("---")

    # --- Content Columns ---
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
        
        content_for_display = gen_data["content"].replace("\n\n", "<br><br>").replace("\n", "<br>")

        st.markdown(
            f"""
            <div style="background-color: #262730; color: #FFFFFF; border-radius: 10px; padding: 20px; border: 1px solid #444; min-height: 250px;">
            {content_for_display}
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.download_button(
            label=t["download_button_label"],
            data=gen_data["content"],
            file_name="marketing_copy.txt",
            mime="text/plain",
            use_container_width=True
        )
