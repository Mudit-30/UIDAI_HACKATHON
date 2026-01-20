# Aadhaar-Satya: Technical Project Report

## 1. Executive Summary
**Project Name:** Aadhaar-Satya | Enterprise Digital Twin
**Objective:** To build a Next-Gen Integrity Protocol that proactively detects synthetic identity fraud and migration surges using Graph Intelligence and Time-Series AI.
**The "Why":** Traditional fraud detection is reactive and siloed. Aadhaar-Satya creates a "Digital Twin" of the enrolment ecosystem to detect *networked* fraud patterns (collusion) that individual checks miss.

---

## 2. Architecture Overview (Front-to-End)
The system follows a modular **Data Engineering Pipeline** architecture:
1.  **Ingestion Layer:** Raw CSV logs (Enrolment, Biometric, Demographic) -> `Pandas` DataFrame.
2.  **Processing Layer (The "Brain"):**
    *   **Graph Engine:** Converts tabular data into a Knowledge Graph (Nodes=Pincodes, Edges=Districts).
    *   **Forecast Engine:** Aggregates daily volumes for time-series forecasting.
    *   **Analysis Pipeline:** Merges data streams to calculate cross-verification metrics (`Bio_Bypass`, `Adult_Ratio`).
3.  **Intelligence Layer:** AI/ML Models run on processed data to flag anomalies.
4.  **Presentation Layer:** A **Streamlit** dashboard serves as the Command Center for officials.

---

## 3. Technology Stack

### Core Logic & Backend
-   **Language:** `Python 3.9+` (Chosen for rich Data Science ecosystem)
-   **Data Processing:** `Pandas`, `NumPy` (High-performance vector operations)
-   **Graph Theory:** `NetworkX` (Graph construction & centrality analysis)

### Artificial Intelligence & ML Models
1.  **Anomaly Detection (Unsupervised):**
    *   **Library:** `scikit-learn`
    *   **Model:** `Isolation Forest` (n_estimators=100, contamination=0.01)
    *   **Purpose:** Detects high-dimensional outliers (e.g., Pincodes with high volume but low biometric success) without labeled training data.
2.  **Graph Neural Networks (GNN):**
    *   **Approximation:** Custom **Message Passing Interface (MPI)** logic implemented in Python.
    *   **Logic:** Simulates "Risk Propagation"—if a District Node is risky, it "infects" connected Pincode Nodes.
3.  **Time-Series Forecasting:**
    *   **Library:** `prophet` (by Meta)
    *   **Model:** Additive Regression Model (Decomposing Trend, Weekly Seasonality).
    *   **Purpose:** Predicts "Safe Zones" for enrolment volume. Real-time data crossing the upper bound = **Migration Alert**.

### Frontend & Visualization
-   **Framework:** `Streamlit` (Rapid Enterprise Dashboarding)
-   **Interactive Charts:** `Plotly Express` & `Plotly Graph Objects` (Drill-down capabilities)
-   **Geospatial:** `PyDeck` (3D Hexagonal Maps on Mapbox style)
-   **Network Viz:** `PyVis` (Interactive Physics-based Graph rendering)

---

## 4. Key Workflows & Methodologies

### A. The "Integrity Protocol" (Data Flow)
1.  **Triangulation:** The system merges three disparate datasets:
    *   `api_data_aadhar_enrolment.csv`
    *   `api_data_aadhar_biometric.csv`
    *   `api_data_aadhar_demographic.csv`
2.  **Feature Engineering:**
    *   **`Adult_Ratio`**: `(Age > 18) / Total_Enrolment`. Used to detect illegal adult infiltration.
    *   **`Bio_Bypass_Ratio`**: `(Enrolment_Count - Biometric_Count) / Enrolment_Count`. Used to detect "Ghost Operators" who skip biometric checks.

### B. The "Graph Intelligence" (GNN Flow)
1.  **Topology Construction:**
    *   **Nodes:** Pincodes (Level 1), Districts (Level 2).
    *   **Edges:** Connectivity (Pincode belongs to District).
2.  **Message Passing:**
    *   Iterative algorithm (2 Hops) where risk scores are averaged and propagated to neighbors.
    *   **Result:** Identifying "Hubs" of fraud that aren't visible in simple row-by-row analysis.

---

## 5. Final Deliverables
1.  **Command Center Dashboard:** A live URL (localhost) showing Real-time Risk Metrics.
2.  **Tactical Maps:** 3D visualization of "Hotspots" for field squad deployment.
3.  **Intelligence Reports:** Auto-generated CSVs (`identified_anomalies.csv`) listing the top critical pincodes for immediate audit.

---

## 6. How to Run
1.  **Install Dependencies:** `pip install -r requirements.txt`
2.  **Run Pipeline:** `graph_engine.py` -> `forecast_engine.py` -> `analysis_pipeline.py`.
3.  **Launch Dashboard:** `streamlit run app.py` (or use `run_aadhaar_satya.bat`).
