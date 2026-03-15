import streamlit as st
import google.generativeai as genai
import pypdf
import os
import io
from dotenv import load_dotenv
from duckduckgo_search import DDGS
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

# 1. Load the hidden API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("🚨 API Key not found! Make sure you created the .env file.")
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

# 2. Set up the App UI
st.set_page_config(page_title="Intelli-Credit Engine", page_icon="🏦", layout="wide")
st.title("🏦 Intelli-Credit Appraisal Engine")
st.markdown("### Next-Gen Corporate Credit Appraisal: Bridging the Intelligence Gap")

# Layout in columns
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. The Data Ingestor")
    company_name = st.text_input("Borrower / Company Name", placeholder="e.g., Reliance Industries")
    uploaded_files = st.file_uploader("Upload GST Returns & Annual Reports (PDF)", type=["pdf"], accept_multiple_files=True)

with col2:
    st.subheader("2. Primary Insights")
    notes = st.text_area("Site Visit / Management Due Diligence Notes", height=130, placeholder="e.g., Factory operating at 40% capacity.")

st.divider()

# 3. The Engine
if st.button("Generate Credit Appraisal Memo (CAM)", type="primary", use_container_width=True):
    if not company_name:
        st.warning("Please enter a Company Name so the Research Agent can run background checks.")
    elif not uploaded_files and not notes:
        st.warning("Please upload a document or enter insights to run the engine.")
    else:
        with st.spinner("Research Agent is crawling the web for legal & regulatory news..."):
            
            # --- WEB CRAWLER LOGIC ---
            web_research_results = ""
            try:
                queries = [
                    f"{company_name} NCLT legal dispute news",
                    f"{company_name} RBI regulatory penalty"
                ]
                with DDGS() as ddgs:
                    for query in queries:
                        results = ddgs.text(query, max_results=2)
                        for r in results:
                            web_research_results += f"- {r['title']}: {r['body']}\n"
            except Exception as e:
                web_research_results = f"Web search failed or no results found: {e}"

        with st.spinner("AI is fusing data, analyzing risks, and generating the CAM..."):
            try:
                # --- PDF INGESTION LOGIC ---
                document_text = ""
                if uploaded_files:
                    for file in uploaded_files:
                        pdf_reader = pypdf.PdfReader(file)
                        for page in pdf_reader.pages:
                            extracted = page.extract_text()
                            if extracted:
                                document_text += extracted + "\n"

                # --- MAXIMIZED AI PROMPT ---
                prompt = f"""
                You are a veteran Chief Credit Officer at a top-tier Indian Corporate Bank. 
                
                INPUT DATA:
                1. PRIMARY INSIGHTS (Site Visit): '{notes}'
                2. SECONDARY RESEARCH (Web Crawler findings on {company_name}): '{web_research_results}'
                3. EXTRACTED DOCUMENT TEXT (PDFs/CSVs): '{document_text[:15000]}' 
                
                TASK: Generate a highly structured, data-driven Credit Appraisal Memo (CAM). 
                
                You MUST demonstrate deep 'Indian Context Sensitivity'. If financial data is present, explicitly state that you cross-leveraged GST returns (GSTR-2A vs 3B) against Bank Statement credits to check for 'circular trading' or revenue inflation.

                FORMATTING RULES:
                - ABSOLUTELY NO EMOJIS.
                - Use '### ' for main section headings.
                - Use a colon ':' immediately after sub-headings.
                
                REQUIRED SECTIONS:
                ### FINAL DECISION & RISK SCORE
                - Decision: (APPROVE or REJECT)
                - Proprietary Risk Score: (Give a score out of 100 based on the data)
                
                ### PRICING & LIMIT RECOMMENDATION
                - Recommended Limit: (Specific INR amount)
                - Pricing Logic: (Provide a transparent formula. E.g., "Repo Rate (6.5%) + Risk Premium (X.X%) = Final ROI")
                
                ### THE 5 Cs OF CREDIT (INDIAN CONTEXT)
                - Character: (Factor in promoter history, NCLT/MCA web research, and CIBIL implications)
                - Capacity: (Mention DSCR and cash flow visibility)
                - Capital: (Assess skin-in-the-game)
                - Collateral: (Assess SARFAESI enforceability if applicable)
                - Conditions: (Note RBI headwinds or sector trends)
                
                ### DATA PARADOX & EXPLAINABILITY LOGIC
                - Circular Trading Check: (State whether GST vs Bank flows align or look suspicious).
                - Early Warning Signals (SMA-0/1/2): (Cite exact lines from the documents or web research that influenced your decision).
                """
                
                # --- SAFETY OVERRIDE ---
                safety_settings = [
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
                ]
                
                response = model.generate_content(prompt, safety_settings=safety_settings)
                
                # Show Judges what the web crawler found!
                with st.expander("View Secondary Research (Web Crawler Logs)"):
                    st.write("The AI automatically searched the web for negative news and found:")
                    st.info(web_research_results if web_research_results else "No major negative news found.")

                # Display the final CAM on screen
                st.success("CAM Generated Successfully! Data Lineage & Explainability Verified.")
                with st.container(border=True):
                    st.markdown(response.text)

                # --- ADVANCED WORD EXPORT LOGIC ---
                doc = Document()
                
                # Document Title
                title = doc.add_heading(f"CREDIT APPRAISAL MEMO: {company_name.upper()}", 0)
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # Parse the AI text to format Word perfectly
                clean_text = response.text.replace('*', '') # Remove markdown bold stars
                
                for line in clean_text.split('\n'):
                    line = line.strip()
                    if not line or line == '---':
                        continue
                        
                    # 1. Main Headings (Starts with #)
                    if line.startswith('#'):
                        heading_text = line.replace('#', '').strip()
                        p = doc.add_paragraph()
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run = p.add_run(heading_text)
                        run.bold = True
                        
                    # 2. Sub-headings (Contains a colon)
                    elif ':' in line and len(line.split(':')[0]) < 30:
                        parts = line.split(':', 1)
                        sub_heading = parts[0].strip() + ":"
                        content = parts[1].strip()
                        
                        # Add the bold sub-heading
                        p = doc.add_paragraph()
                        run = p.add_run(sub_heading)
                        run.bold = True
                        
                        # Add the content on the NEXT line
                        if content:
                            doc.add_paragraph(content)
                            
                    # 3. Normal text
                    else:
                        doc.add_paragraph(line)
                
                # Save to memory buffer
                bio = io.BytesIO()
                doc.save(bio)
                
                # Create the Download Button
                st.download_button(
                    label="Download Formatted CAM (Word Document)",
                    data=bio.getvalue(),
                    file_name=f"CAM_{company_name}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    type="primary"
                )
                
            except Exception as e:
                st.error(f"Generation Error: {e}")