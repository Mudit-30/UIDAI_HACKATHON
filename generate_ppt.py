from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()

    # --- THEME COLORS ---
    # Dark Govt Theme
    background_color = RGBColor(5, 5, 5) # Almost Black
    accent_color = RGBColor(79, 139, 249) # Blue
    highlight_color = RGBColor(157, 78, 221) # Purple
    text_color = RGBColor(255, 255, 255) # White

    def set_slide_background(slide):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = background_color

    def add_title_slide(title_text, subtitle_text):
        slide_layout = prs.slide_layouts[0] # Title Slide
        slide = prs.slides.add_slide(slide_layout)
        set_slide_background(slide)
        
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = title_text
        title.text_frame.paragraphs[0].font.color.rgb = accent_color
        title.text_frame.paragraphs[0].font.bold = True
        
        subtitle.text = subtitle_text
        subtitle.text_frame.paragraphs[0].font.color.rgb = text_color

    def add_content_slide(title_text, content_items):
        slide_layout = prs.slide_layouts[1] # Title and Content
        slide = prs.slides.add_slide(slide_layout)
        set_slide_background(slide)
        
        # Title
        title = slide.shapes.title
        title.text = title_text
        title.text_frame.paragraphs[0].font.color.rgb = accent_color
        title.text_frame.paragraphs[0].font.size = Pt(36)
        
        # Content
        content_place = slide.placeholders[1]
        tf = content_place.text_frame
        tf.text = content_items[0]
        tf.paragraphs[0].font.color.rgb = text_color
        tf.paragraphs[0].font.size = Pt(20)

        for item in content_items[1:]:
            p = tf.add_paragraph()
            p.text = item
            p.font.color.rgb = text_color
            p.font.size = Pt(20)
            p.space_before = Pt(14)

    # --- SLIDES ---

    # 1. Title
    add_title_slide("Aadhaar-Satya | Enterprise Digital Twin", "Next-Gen Integrity Protocol for Fraud Detection & Governance")

    # 2. Problem Statement
    add_content_slide("Problem Statement: The Invisible Threat", [
        "Systemic Fraud: Fraudulent operators creating fake identities.",
        "Biometric Bypass: Operators enrolling adults without capturing proper biometrics.",
        "Collusion Networks: Organized fraud rings operating across multiple pincodes.",
        "Migration Surges: Sudden spikes in border districts often go undetected.",
        "Challenge: Existing systems detect individual errors but miss the NETWORKED reality."
    ])

    # 3. Solution
    add_content_slide("The Solution: 'Aadhaar-Satya'", [
        "A Real-time Command Center mirroring the physical enrolment ecosystem.",
        "Integrity Protocol v2.5: Cross-verifies Demographic & Biometric streams.",
        "Graph Intelligence Unit (GNN): Detects collision using Neural Networks.",
        "Predictive Pulse: AI (Prophet) to forecast and flag migration surges.",
        "Geospatial Ops: 3D Tactical Maps for field deployment."
    ])

    # 4. Technical Implementation
    add_content_slide("Technical Implementation", [
        "Core Engine: Python 3.9+",
        "AI Models:",
        "   - Anomaly Detection: IsolationForest (Unsupervised)",
        "   - Forecasting: Meta's Prophet (Time-series)",
        "   - Graph AI: NetworkX & Custom GNN Message Passing",
        "Visualization: Streamlit, Plotly, PyDeck (3D Maps)"
    ])

    # 5. Data Analysis Methodology
    add_content_slide("Data Analysis Methodology", [
        "Cross-Source Verification: Enrolment + Biometric + Demographic Logs.",
        "Feature Engineering:",
        "   - Adult Ratio (>0.9 indicates suspicious bulk enrolment)",
        "   - Bio-Bypass Ratio (Discrepancy in scan logs)",
        "Model: Unsupervised Learning trained on 500k+ records."
    ])

    # 6. Key Findings
    add_content_slide("Key Findings & Intelligence", [
        "Critical Zones: High-risk clusters detected in Meghalaya (West Khasi Hills) & Assam.",
        "Anomaly Pattern: Pincode 793119 showed 83% Adult Ratio (Avg is 20-30%).",
        "Bio-Bypass: 'Ghost' centers correlate with low biometric capture rates.",
        "Network Effect: Fraud spreads via operator movement across neighboring districts."
    ])

    # 7. Visualization Strategy
    add_content_slide("Visualization Strategy", [
        "3D Hexagon Maps: Visualizing 'Footfall Density' to guide field squads.",
        "Graph Network (GNN): 'Spider Web' visualization of operator collusion.",
        "Sunburst Charts: Hierarchical drill-down (State -> District -> Pincode).",
        "Real-time Alerts: Live feed of checking thresholds."
    ])

    # 8. Impact
    add_content_slide("Impact & Applicability", [
        "Social Impact: Protects national identity and welfare distribution.",
        "Administrative: Reduces manual audit time by 90% via Precision Targeting.",
        "Scalability: Processes 500k+ records in seconds.",
        "Conclusion: Moving from Reactive Checking to Proactive Threat Intelligence."
    ])

    # 9. End
    add_title_slide("Thank You", "Ready for Deployment")

    save_path = "Aadhaar_Satya_Presentation.pptx"
    prs.save(save_path)
    print(f"Presentation saved to {save_path}")

if __name__ == "__main__":
    create_presentation()
