import streamlit as st
import time

# Page configuration
st.set_page_config(
    layout="wide",
    page_title="CasvuAI | Autonomous Content Engine"
)

# Sidebar for settings
with st.sidebar:
    st.header("Settings")
    sme_url = st.text_input("SME Company URL")
    target_geo = st.selectbox("Target Geography", ["Finland", "Germany", "UK"])
    language = st.selectbox("Language", ["Finnish", "English", "German"])
    brand_tone = st.slider("Brand Tone (Formal to Playful)", 0, 100, 50)

# Main page content
st.title("**CasvuAI: Autonomous Content Engine**")
st.subheader("An automated pipeline for brand analysis and geo-optimized content generation.")

# Trigger button
analyze_button = st.button("Analyze Brand & Generate Content", use_container_width=True)

if analyze_button:
    with st.status("Initializing CasvuAI Engine...") as status:
        time.sleep(1)
        status.write("1. Scraping website brand assets...")
        time.sleep(1)
        status.write("2. Analyzing visual DNA and tone...")
        time.sleep(1)
        status.write("3. Generating GEO-optimized copy...")
        status.update(label="Complete!", state="complete")

    # Output: Two columns
    col1, col2 = st.columns(2)

    with col1:
        st.header("Visual Brand DNA")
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
        st.header("Marketing Content")
        
        # Mock content based on selections
        if target_geo == "Finland" and language == "Finnish":
            content = """
            #### **Löydä Kasvupotentiaalisi Suomessa**

            **Otsikko (SEO-optimoitu):** *Paras [Toimialasi] Ratkaisu Suomessa | [Yrityksesi Nimi]*

            **Some-julkaisu (LinkedIn):**
            Oletko valmis valloittamaan Suomen markkinat? 🇫🇮 Meidän innovatiivinen ratkaisumme auttaa yritystäsi saavuttamaan paikalliset asiakkaat tehokkaasti. Tutustu, miten voimme kiihdyttää kasvuasi. #Suomi #B2B #Markkinointi #Kasvu
            """
        elif target_geo == "Germany" and language == "German":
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

        # "sleek markdown box"
        st.markdown(
            f"""
            <div style="background-color: #262730; color: #FFFFFF; border-radius: 10px; padding: 20px; border: 1px solid #444;">
            {content}
            </div>
            """,
            unsafe_allow_html=True
        )
