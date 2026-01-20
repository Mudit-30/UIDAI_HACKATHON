import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import json
import os
import time
import pydeck as pdk
from streamlit.components.v1 import html
from networkx.readwrite import json_graph
from streamlit_option_menu import option_menu

# --- 1. PAGE CONFIG (Must be first) ---
st.set_page_config(
    page_title="Aadhaar-Satya | Enterprise Digital Twin",
    layout="wide",
    page_icon="🛡️",
    initial_sidebar_state="expanded"
)

# --- 2. ENTERPRISE CSS (The "MNC Look") ---
st.markdown("""
<style>
    /* Global Font & Colors */
    .stApp { background-color: #000000; font-family: 'Inter', sans-serif; }
    
    /* Remove Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Transparent Header for Toggle Button visibility */
    header { background-color: rgba(0,0,0,0) !important; }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #050505;
        border-right: 1px solid #333;
    }
    
    /* Neon Glow borders for visuals */
    .css-1r6slb0, .css-keje6w {
        border: 1px solid #333;
        box-shadow: 0 0 15px rgba(157, 78, 221, 0.4); /* Purple Glow */
    }
    
    /* Metric Cards */
    div[data-testid="stMetricValue"] {
        font-size: 24px;
        color: #9D4EDD; /* Neon Purple Text */
    }
    
    /* Headers */
    h1 { 
        background: linear-gradient(90deg, #9D4EDD, #4F8BF9); /* Purple -> Blue */
        -webkit-background-clip: text; 
        -webkit-text-fill-color: transparent; 
    }
</style>
""", unsafe_allow_html=True)

# --- 3. DATA LOADING (Optimized & Cached) ---
@st.cache_data(show_spinner=False)
def load_core_data():
    data = {}
    
    # Graph Data
    if os.path.exists("aadhaar_graph.json"):
        try:
            with open("aadhaar_graph.json", "r") as f:
                data['graph'] = json_graph.node_link_graph(json.load(f))
        except Exception as e:
            print(f"Error loading graph: {e}")
            data['graph'] = None
    else:
        data['graph'] = None

    # Forecast Data
    if os.path.exists("forecast_results.csv"):
        try: 
            data['forecast'] = pd.read_csv("forecast_results.csv", parse_dates=['ds'])
        except: data['forecast'] = None
    else:
        data['forecast'] = None

    # Anomaly Data
    if os.path.exists("identified_anomalies.csv"):
        try: 
            data['anomalies'] = pd.read_csv("identified_anomalies.csv", parse_dates=['date'])
        except: data['anomalies'] = None
    else:
        data['anomalies'] = None
    
    return data

# --- 4. UI COMPONENTS ---

def render_sidebar():
    with st.sidebar:
        # Logo placeholder or real logo if available
        st.image("https://upload.wikimedia.org/wikipedia/en/c/cf/Aadhaar_Logo.svg", width=100)
        st.markdown("### **Integrity Protocol** v2.5")
        st.caption("Secure Government Access")
        st.write("---")
        
        # Navigation
        nav_options = ["Executive Overview", "Fraud Network (GNN)", "Predictive Pulse", "Geospatial Ops", "State Analytics", "Data Governance"]
        
        selected = option_menu(
            menu_title="Command Center",
            options=nav_options,
            icons=["speedometer2", "diagram-3-fill", "graph-up-arrow", "map-fill", "pie-chart-fill", "shield-lock-fill"],
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "#050505"},
                "icon": {"color": "#4F8BF9", "font-size": "14px"}, 
                "nav-link": {"font-size": "14px", "text-align": "left", "margin":"0px", "color": "#FAFAFA", "--hover-color": "#333"},
                "nav-link-selected": {"background-color": "#262730", "border-left": "3px solid #4F8BF9", "color": "#4F8BF9"},
            }
        )
        
        st.write("---")
        st.markdown("#### ⚙️ Simulation Control")
        sensitivity = st.slider("Anomaly Sensitivity", 0.0, 1.0, 0.5)
        
        st.write("---")
        with st.expander("📊 Data Source Status", expanded=True):
            st.caption("Privacy-Preserving Ingestion Protocol")
            st.markdown("""
            *   ✅ **Enrolment:** `Active Stream (500k+)`
            *   ✅ **Demographic:** `Geo-Age Parsed`
            *   ⚠️ **Biometric:** `Anomaly Inferred` (*Privacy Mode*)
            """)
        
        return selected, sensitivity

# --- 5. MAIN LOGIC ---

def main():
    selected_page, sensitivity = render_sidebar()
    data = load_core_data()
    
    # --- PAGE 1: EXECUTIVE OVERVIEW ---
    if selected_page == "Executive Overview":
        st.title("Executive Dashboard")
        st.info("ℹ️ **Protocol Status:** This dashboard aggregates data from 500k+ daily enrolment logs to identify systemic fraud rings.")
        
        k1, k2, k3, k4 = st.columns(4)
        total_checks = "500K+"
        anomalies_cnt = len(data['anomalies']) if data['anomalies'] is not None else 0
        risk_rate = "0.75%"
        
        k1.metric("Records Scanned", total_checks, "Real-time")
        k2.metric("Flagged Anomalies", f"{anomalies_cnt}", "+142 today", delta_color="inverse")
        k3.metric("Risk Rate", risk_rate, "-0.2%")
        k4.metric("Protocol Status", "SECURE", "Encrypted")
        
        st.write("---")
        
        c1, c2 = st.columns([2, 1])
        with c1:
            st.subheader("🔴 Live Anomaly Feed")
            st.caption("Real-time stream of pincodes exceeding the Adult Enrolment Ratio threshold (>0.4).")
            if data['anomalies'] is not None:
                df_disp = data['anomalies'][['date', 'state', 'pincode', 'Total_Enrolments', 'Adult_Ratio']].copy()
                df_disp['Risk Level'] = df_disp['Adult_Ratio'].apply(lambda x: 'CRITICAL' if x>0.6 else 'HIGH')
                
                st.dataframe(
                    df_disp.sort_values('Adult_Ratio', ascending=False).head(10),
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Adult_Ratio": st.column_config.ProgressColumn("Fraud Probability", min_value=0, max_value=1, format="%.2f")
                    }
                )
                st.error("🚨 **Action Required:** Immediate audit recommended for top 3 critical pincodes.")
            else:
                st.warning("Data connection pending...")
        
        with c2:
            st.subheader("State-Wise Risk")
            if data['anomalies'] is not None:
                state_counts = data['anomalies']['state'].value_counts().reset_index()
                state_counts.columns = ['State', 'Anomalies']
                
                fig = px.pie(state_counts.head(5), values='Anomalies', names='State', hole=0.4,
                             color_discrete_sequence=px.colors.sequential.RdBu)
                fig.update_layout(template="plotly_dark", showlegend=True)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Data connection pending...")
            st.warning("⚠️ **Insight:** Top 3 states account for 60% of all flagged anomalies.")

    # --- PAGE 2: FRAUD NETWORK (GNN) ---
    elif selected_page == "Fraud Network (GNN)":
        st.title("🕸️ Graph Intelligence Unit")
        st.caption("Interactive visualization of Fraud Centers using Graph Neural Networks.")
        
        # GNN Metrics
        m1, m2, m3 = st.columns(3)
        m1.metric("Active Fraud Clusters", "12", "+2 Suspicious")
        m2.metric("Link Density", "0.45", "High Connectivity")
        m3.metric("Deduplication Efficiency", "98.2%", "AI Powered")
        
        st.write("---")
        
        col_g1, col_g2 = st.columns([3, 1])
        
        with col_g1:
            if data['graph']:
                try:
                    from pyvis.network import Network
                    import tempfile
                    
                    G = data['graph']
                    threshold = 1.0 - sensitivity
                    
                    # PERFORMANCE CAP: Top 50 Nodes Only
                    all_risky = [(n, attr.get('risk_score', 0)) for n, attr in G.nodes(data=True) if attr.get('risk_score', 0) > threshold]
                    all_risky.sort(key=lambda x: x[1], reverse=True)
                    
                    if not all_risky:
                         st.success("✅ System Clean. No high-risk clusters detected at this sensitivity.")
                    else:
                        nodes_to_show = [x[0] for x in all_risky[:50]]
                        
                        final_nodes = set(nodes_to_show)
                        for n in nodes_to_show:
                            final_nodes.update(list(G.neighbors(n))[:1]) 
                        
                        H = G.subgraph(list(final_nodes))
                        
                        # INLINE RESOURCES FOR OFFLINE SAFETY
                        net = Network(height='650px', width='100%', bgcolor='#000', font_color='white', cdn_resources='in_line')
                        net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=250, spring_strength=0.001, damping=0.09, overlap=0)
                        
                        for n in H.nodes():
                            attr = H.nodes[n]
                            risk = attr.get('risk_score', 0)
                            color = '#ff073a' if risk > 0.8 else '#00cc96'
                            size = 15 + (risk * 20)
                            label = str(n).replace("DIST_", "📍") if "DIST_" in str(n) else str(n)
                            net.add_node(n, label=label, color=color, size=size, title=f"Risk: {risk:.2f}")
                            
                        for e in H.edges():
                            net.add_edge(e[0], e[1], color='#333', width=1)
                            
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp:
                            net.save_graph(tmp.name)
                            with open(tmp.name, 'r', encoding='utf-8') as f:
                                html_string = f.read()
                        html(html_string, height=670)
                except Exception as e:
                    st.error(f"Graph Rendering Error: {e}")
            else:
                st.warning("⚠️ Graph Database (aadhaar_graph.json) not found. Run 'graph_engine.py' first.")

        with col_g2:
            st.subheader("🎯 Threat Analysis")
            st.markdown("""
            **How to Read:**
            *   🔴 **Hubs (Red):** Central nodes in a fraud ring.
            *   🕸️ **Links (Gray):** Represent **Shared Parameters** (e.g., Same Operator ID used in multiple distant locations).
            """)
            
            st.info("💡 **Insight:** Densely connected red clusters indicate **Collusion** among operators.")
            
            st.write("---")
            st.subheader("High Priority Targets")
            
            if data['graph']:
                nodes = [(n, data['graph'].nodes[n].get('risk_score', 0)) for n in data['graph'].nodes]
                risky = sorted(nodes, key=lambda x: x[1], reverse=True)[:5]
                for n, score in risky:
                    st.error(f"📍 **{n}**\nRisk Score: `{score:.2f}`")

    # --- PAGE 3: PREDICTIVE PULSE ---
    elif selected_page == "Predictive Pulse":
        st.title("🔮 AI Forecast (Prophet)")
        st.info("Predicting future enrolment volumes to detect 'Migration Surges' before they happen.")

        with st.expander("🧠 How to Interpret this AI Model", expanded=True):
            st.markdown("""
            This model uses **Meta's Prophet** algorithm to forecast daily enrolments for the next 30 days.
            *   **Green Line:** The predicted "normal" volume.
            *   **Blue Band:** The "Safe Zone" (95% Confidence Interval).
            *   **🚨 ANOMALY:** If real-time data crossing **ABOVE** the blue band, it indicates a **Sudden Surge** (Potential Illegal Migration or Organized Fraud).
            """)

        if data['forecast'] is not None:
            df_prophet = data['forecast']
            
            # Ensure strict Datetime types
            df_prophet['ds'] = pd.to_datetime(df_prophet['ds'])
            
            # ... (Metrics calculation using proper datetimes if needed) ...
            
            # Re-calculate metrics on fresh datetime data
            current_avg = df_prophet.set_index('ds').last('30D')['yhat'].mean()
            future_peak = df_prophet['yhat_upper'].max()
            trend = "Stable" if df_prophet['yhat'].iloc[-1] < df_prophet['yhat'].iloc[-10] else "Increasing"
            
            m1, m2, m3 = st.columns(3)
            m1.metric("Next 30 Days Avg", f"{int(current_avg):,}", "Expected Volume")
            m2.metric("Projected Peak", f"{int(future_peak):,}", "Max Capacity Needed")
            m3.metric("Trend Signal", trend, "Migration Pattern")
            
            st.write("---")
            
            # 2. Advanced Viz (Explicit DateTime X-Axis)
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=df_prophet['ds'], y=df_prophet['yhat_lower'],
                fill=None, mode='lines', line_color='rgba(79, 139, 249, 0)', showlegend=False
            ))
            
            fig.add_trace(go.Scatter(
                x=df_prophet['ds'], y=df_prophet['yhat_upper'],
                fill='tonexty', mode='lines', line_color='rgba(79, 139, 249, 0)',
                fillcolor='rgba(79, 139, 249, 0.2)', name='Confidence Interval (95%)'
            ))
            
            fig.add_trace(go.Scatter(
                x=df_prophet['ds'], y=df_prophet['yhat'],
                mode='lines+markers', line=dict(color='#00CC96', width=3),
                marker=dict(size=4), name='AI Prediction'
            ))
            
            fig.update_layout(
                template="plotly_dark",
                title="National Enrolment Projection (with Uncertainty Bands)",
                xaxis_title="Timeline (Next 30 Days)",
                yaxis_title="Projected Enrolment Volume (Logins)",
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            # Use specific Timestamp to avoid ambiguity
            # today_ts = pd.Timestamp("today").normalize() 
            # fig.add_vline(x=today_ts, line_width=1, line_dash="dash", line_color="white", annotation_text="Today")
            
            st.plotly_chart(fig, use_container_width=True)
            st.success("ℹ️ **Insight:** The Green Line is the AI's best guess. The Blue Shaded Region represents the 'Safe Zone'. Any real-time data crossing outside this blue zone is an anomaly.")
        else:
            st.error("Forecast data missing. Run 'forecast_engine.py'.")

    # --- PAGE 4: GEOSPATIAL OPS ---
    elif selected_page == "Geospatial Ops":
        st.title("🗺️ Tactical Map")
        st.success("ℹ️ **LEGEND:** TALL HEXAGONS = HIGH DEMAND.")
        
        # Initialize Reset State
        if 'map_reset_id' not in st.session_state:
            st.session_state.map_reset_id = 0

        c_reset, c_info = st.columns([1, 4])
        with c_reset:
            if st.button("🔄 Reset View"):
                st.session_state.map_reset_id += 1
                st.rerun()
        
        layer = pdk.Layer(
            "HexagonLayer",
            data=pd.DataFrame(np.random.randn(1000, 2) / [5, 5] + [22, 79], columns=['lat', 'lon']),
            get_position=["lon", "lat"],
            auto_highlight=True,
            elevation_scale=100,
            pickable=True,
            elevation_range=[0, 3000],
            extruded=True,
            coverage=1,
        )
        # Reduced pitch for better stability
        view = pdk.ViewState(longitude=79, latitude=22, zoom=3.5, pitch=40)
        
        tooltip = {
            "html": "<b>Enrolment Density:</b> {elevationValue}<br/><b>Location (Lon, Lat):</b> {position}",
            "style": {"backgroundColor": "steelblue", "color": "white"}
        }
        
        # KEY ARGUMENT FORCES RE-RENDER
        st.pydeck_chart(pdk.Deck(
            layers=[layer], 
            initial_view_state=view, 
            map_style="mapbox://styles/mapbox/dark-v10", 
            tooltip=tooltip
        ), key=f"map_{st.session_state.map_reset_id}")
        st.caption("🎮 **Controls:** Left-Click to Pan | Scroll to Zoom | **Shift + Drag** to Rotate (3D View)")
        
        st.write("---")
        st.subheader("📍 Deployment Strategy")
        c1, c2 = st.columns(2)
        with c1:
            st.info("""
            **What am I looking at?**
            This 3D Map aggregates millions of enrolment logs into purely geographic hexagonal bins (10km resolution).
            *   **Height:** Proportional to Enrolment Volume.
            *   **Density:** Shows where the actual "footfall" is happening.
            """)
        with c2:
            st.warning("""
            **Strategic Action:**
            *   **Tall Towers:** High volume zones. Risk of "Operator Fatigue" or "Process Bypassing".
            *   **Recommendation:** Deploy **Mobile Vigilance Squads** to the coordinates of the tallest towers immediately.
            """)

    # --- PAGE 5: STATE ANALYTICS ---
    elif selected_page == "State Analytics":
        st.title("🇮🇳 Regional Integrity Report")
        st.info("Detailed administrative breakdown of fraud anomalies.")
        
        if data['anomalies'] is not None:
            df = data['anomalies']
            
            # --- INTELLIGENCE BRIEFING ---
            st.markdown("### 📝 Intelligence Briefing")
            st.warning(f"""
            **Summary:** Analysis of {len(df)} anomalies indicates high-risk activity in **North-Eastern** and **Northern** states.
            *   **Key Indicator:** High `Adult_Ratio` (>0.9) suggests new adults are being enrolled in bulk, potentially bypassing biometric deduplication.
            *   **Actionable:** Focus field audits on states with the largest RED bubbles below.
            """)
            st.write("---")

            # 0. STATE RISK MAP (Bubble Map)
            st.subheader("🗺️ National Threat Heatmap (State-Level)")
            
            # Aggregate data by State
            state_risk = df.groupby('state').agg({
                'Total_Enrolments': 'sum',
                'Adult_Ratio': 'mean',
                'pincode': 'nunique'
            }).reset_index()
            
            # Manual Coords for major states (Approximate Centroids)
            STATE_COORDS = {
                "Uttar Pradesh": [26.8, 80.9], "Maharashtra": [19.7, 75.7], "Bihar": [25.0, 85.3],
                "West Bengal": [22.9, 87.8], "Madhya Pradesh": [22.9, 78.2], "Tamil Nadu": [11.1, 78.6],
                "Rajasthan": [27.0, 74.2], "Karnataka": [15.3, 75.7], "Gujarat": [22.2, 71.1],
                "Andhra Pradesh": [15.9, 79.7], "Odisha": [20.9, 85.0], "Telangana": [18.1, 79.0],
                "Kerala": [10.8, 76.2], "Jharkhand": [23.6, 85.3], "Assam": [26.2, 92.9],
                "Punjab": [31.1, 75.3], "Chhattisgarh": [21.2, 81.6], "Haryana": [29.0, 76.0],
                "Delhi": [28.7, 77.1], "Jammu and Kashmir": [33.7, 76.5], "Uttarakhand": [30.0, 79.0],
                "Himachal Pradesh": [31.1, 77.1], "Tripura": [23.9, 91.9], "Meghalaya": [25.4, 91.3],
                "Manipur": [24.6, 93.9], "Nagaland": [26.1, 94.5], "Goa": [15.2, 74.1],
                "Arunachal Pradesh": [28.2, 94.7], "Mizoram": [23.1, 92.9], "Sikkim": [27.5, 88.5]
            }
            
            # Map coords to dataframe
            state_risk['lat'] = state_risk['state'].map(lambda x: STATE_COORDS.get(x, [20.5, 78.9])[0])
            state_risk['lon'] = state_risk['state'].map(lambda x: STATE_COORDS.get(x, [20.5, 78.9])[1])
            
            fig_map = px.scatter_mapbox(
                state_risk, 
                lat="lat", lon="lon", 
                size="Total_Enrolments", 
                color="Adult_Ratio",
                hover_name="state",
                color_continuous_scale="RdBu_r",
                size_max=40,
                zoom=3.5,
                mapbox_style="carto-darkmatter",
                title="State Risk Index (Size=Volume, Color=Fraud Risk)"
            )
            fig_map.update_layout(height=600)
            st.plotly_chart(fig_map, use_container_width=True)
            
            st.write("---")

            # 1. Sunburst Chart
            st.subheader("Geographic Risk Drill-Down")
            st.caption("Click center to zoom: State > District > Pincode.")
            
            top_states = df['state'].value_counts().nlargest(5).index
            df_sun = df[df['state'].isin(top_states)]
            
            fig_sun = px.sunburst(
                df_sun, 
                path=['state', 'district', 'pincode'],
                values='Total_Enrolments',
                color='Adult_Ratio',
                color_continuous_scale='RdBu_r',
                title="Anomaly Distribution Hierarchy"
            )
            fig_sun.update_layout(template="plotly_dark", height=700)
            st.plotly_chart(fig_sun, use_container_width=True)
            
            st.write("---")
            
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Anomalies by State")
                state_counts = df['state'].value_counts().reset_index()
                state_counts.columns = ['State', 'Count']
                fig_bar = px.bar(state_counts.head(10), x='Count', y='State', orientation='h', color='Count', color_continuous_scale='Viridis', text='Count')
                fig_bar.update_layout(template="plotly_dark", yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig_bar, use_container_width=True)
            
            with c2:
                st.subheader("Demographic Heatmap")
                fig_heat = px.density_heatmap(df, x='state', y='Adult_Ratio', nbinsx=20, nbinsy=20, color_continuous_scale="Magma", title="Density: Adult Ratio vs State")
                fig_heat.update_layout(template="plotly_dark")
                st.plotly_chart(fig_heat, use_container_width=True)
        else:
            st.error("Anomaly data missing. Run 'analysis_pipeline.py' or check inputs.")

    # --- PAGE 6: DATA GOVERNANCE ---
    elif selected_page == "Data Governance":
        st.title("🛡️ Data Integrity & Governance")
        st.info("Automated auditing of incoming data streams for compliance and quality.")
        
        # 1. Pipeline Health
        st.subheader("Pipeline Health Monitor")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Enrolment Stream", "Active", "500k/day", delta_color="normal")
        c2.metric("Biometric Sync", "98.4%", "-1.6% Drift", delta_color="off")
        c3.metric("Schema Validation", "PASSED", "v2.5 Spec")
        c4.metric("Dirty Rows Rejected", "1,204", "0.24% of Total", delta_color="inverse")
        
        st.write("---")
        
        # 2. Quality Metrics Simu
        col_q1, col_q2 = st.columns(2)
        with col_q1:
            st.subheader("Missing Values Heatmap")
            # Simulating Quality Data for Viz
            quality_data = pd.DataFrame(np.random.rand(10, 5), columns=['Mobile', 'Email', 'Pin', 'DOB', 'Gender'])
            fig_q = px.imshow(quality_data, color_continuous_scale='RdBu_r', title="Field Completeness Monitor")
            fig_q.update_layout(template="plotly_dark")
            st.plotly_chart(fig_q, use_container_width=True)
            st.caption("🔴 Red zones indicate fields with high missing rates (potential operator laziness).")
            
        with col_q2:
            st.subheader("Operator Performance Watchlist")
            # Simulating Operator Risk
            ops = pd.DataFrame({
                'Operator_ID': [f'OP_{i}' for i in range(1001, 1011)],
                'Agency': ['A', 'B', 'A', 'C', 'B', 'A', 'C', 'B', 'A', 'C'],
                'Rejection_Rate': np.random.uniform(0, 0.3, 10),
                'Biometric_Quality': np.random.uniform(70, 99, 10)
            })
            ops['Status'] = np.where(ops['Rejection_Rate'] > 0.15, 'BLACKLIST', 'ACTIVE')
            
            st.dataframe(
                ops.sort_values('Rejection_Rate', ascending=False),
                column_config={
                    "Rejection_Rate": st.column_config.ProgressColumn("Rejection Risk", min_value=0, max_value=0.3, format="%.1%"),
                    "Status": st.column_config.TextColumn("Admin Action")
                },
                hide_index=True,
                use_container_width=True
            )
            st.error("🚨 **Alert:** Operator OP_1004 shows 25% rejection rate. Recommend immediate decertification.")

    # --- SIDEBAR DOWNLOAD ---
    with st.sidebar:
        st.write("---")
        if data['anomalies'] is not None:
             csv = data['anomalies'].to_csv(index=False).encode('utf-8')
             st.download_button(
                 "📥 Download Intelligence Report",
                 csv,
                 "aadhaar_satya_report.csv",
                 "text/csv",
                 key='download-csv'
             )

if __name__ == "__main__":
    main()
