import streamlit as st
import requests
import json
import pandas as pd
import time
import os

# --- CONFIGURATION ---
st.set_page_config(
    page_title="Bank Churn Sentinel",
    page_icon="🤖",
    layout="wide",
)

# --- STYLING ---
# We use !important to force readability in both light and dark modes
st.markdown("""
    <style>
    /* Universal Text Reset to White */
    .stApp, .stApp * {
        color: #ffffff !important;
    }
    
    /* Global Background - Dark */
    .stApp {
        background-color: #0e1117 !important;
    }

    /* Sidebar Styling - Darker */
    section[data-testid="stSidebar"] {
        background-color: #1a1c24 !important;
        border-right: 1px solid #3d4150;
    }
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    /* Input Fields Reset for Dark Theme */
    .stTextInput input, .stNumberInput input, .stSelectbox div {
        color: #ffffff !important;
        background-color: #262730 !important;
        border: 1px solid #4a4d5a !important;
    }
    
    /* Header Styling */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Button Styling - Vibrant Blue */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3.5em;
        background-color: #007bff !important;
        color: white !important;
        border: none;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #0056b3 !important;
        box-shadow: 0 4px 12px rgba(0,123,255,0.4);
    }

    /* Custom Cards - Glassmorphism style */
    .prediction-card {
        padding: 2.5rem;
        border-radius: 20px;
        background-color: #262730 !important;
        border: 1px solid #3d4150;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4);
        text-align: center;
        margin: 2rem 0;
    }
    
    .risk-low { color: #28a745 !important; }
    .risk-medium { color: #ffc107 !important; }
    .risk-high { color: #ff4b4b !important; }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #1a1c24;
        border-radius: 8px 8px 0 0;
        padding: 0 20px;
        color: #ffffff !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #262730 !important;
        border-bottom: 2px solid #007bff !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
st.sidebar.title("Settings")
api_base_url = st.sidebar.text_input("FastAPI Base URL", value="http://localhost:8000")
st.sidebar.info("Enter your local or deployed API URL (e.g., https://bank-churn-app.azurecontainerapps.io)")

# --- MAIN UI ---
st.title("🏦 Bank Churn Prediction Dashboard")
st.markdown("Predict customer churn and monitor model performance in real-time.")

tab1, tab2, tab3 = st.tabs(["📊 Prediction", "🔬 Drift Monitoring", "📁 Batch (CSV)"])

# --- TAB 1: INDIVIDUAL PREDICTION ---
with tab1:
    st.header("Customer Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        credit_score = st.number_input("Credit Score", 300, 850, 650)
        age = st.number_input("Age", 18, 100, 35)
        tenure = st.slider("Tenure (Years)", 0, 10, 5)
        
    with col2:
        balance = st.number_input("Balance ($)", 0.0, 500000.0, 50000.0)
        num_products = st.selectbox("Number of Products", [1, 2, 3, 4], index=1)
        has_card = st.toggle("Has Credit Card", value=True)
        
    with col3:
        is_active = st.toggle("Is Active Member", value=True)
        salary = st.number_input("Estimated Salary ($)", 0.0, 200000.0, 75000.0)
        geography = st.selectbox("Geography", ["France", "Germany", "Spain"])

    # Prepare input data
    input_data = {
        "CreditScore": credit_score,
        "Age": age,
        "Tenure": tenure,
        "Balance": balance,
        "NumOfProducts": num_products,
        "HasCrCard": 1 if has_card else 0,
        "IsActiveMember": 1 if is_active else 0,
        "EstimatedSalary": salary,
        "Geography_Germany": 1 if geography == "Germany" else 0,
        "Geography_Spain": 1 if geography == "Spain" else 0
    }

    if st.button("Predict Churn Risk"):
        with st.spinner("Analyzing data..."):
            try:
                response = requests.post(f"{api_base_url}/predict", json=input_data)
                
                if response.status_code == 200:
                    result = response.json()
                    prob = result['churn_probability']
                    risk = result['risk_level']
                    
                    st.markdown("---")
                    c1, c2, c3 = st.columns([1, 2, 1])
                    with c2:
                        risk_class = f"risk-{risk.lower()}"
                        st.markdown(f"""
                            <div class="prediction-card">
                                <h3>Prediction Result</h3>
                                <h1 class="{risk_class}">{risk.upper()} RISK</h1>
                                <p>Probability of Churn: <strong>{prob:.2%}</strong></p>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        if prob > 0.5:
                            st.warning("Action Recommended: Proactively reach out to this customer.")
                        else:
                            st.success("Customer is likely to stay.")
                else:
                    st.error(f"Error from API: {response.text}")
            except Exception as e:
                st.error(f"Could not connect to API: {e}")

# --- TAB 3: BATCH PREDICTION ---
with tab3:
    st.header("Batch Customer Prediction")
    st.write("Test multiple customers at once by uploading a CSV or selecting a local file.")
    
    mode = st.radio("Choose Input Method", ["Upload CSV", "Select from Local 'data/' Folder"])
    df = None
    
    if mode == "Upload CSV":
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
    else:
        data_dir = "data"
        if os.path.exists(data_dir):
            csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
            selected_file = st.selectbox("Select a file from the 'data/' directory", csv_files)
            if selected_file:
                df = pd.read_csv(os.path.join(data_dir, selected_file))
        else:
            st.error("The 'data/' directory was not found.")

    if df is not None:
        try:
            st.write("### Data Preview")
            st.dataframe(df.head())
            
            REQUIRED_COLUMNS = [
                "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts", 
                "HasCrCard", "IsActiveMember", "EstimatedSalary", 
                "Geography_Germany", "Geography_Spain"
            ]
            
            missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
            
            if missing:
                st.error(f"Missing required columns: {', '.join(missing)}")
            else:
                if st.button("Run Batch Prediction"):
                    with st.spinner("Processing batch..."):
                        features_df = df[REQUIRED_COLUMNS]
                        records = features_df.to_dict(orient="records")
                        
                        response = requests.post(f"{api_base_url}/predict/batch", json=records)
                        
                        if response.status_code == 200:
                            results = response.json()
                            predictions_df = pd.DataFrame(results)
                            final_df = pd.concat([df.reset_index(drop=True), predictions_df], axis=1)
                            
                            st.subheader("Prediction Results")
                            c1, c2, c3 = st.columns(3)
                            total_customers = len(final_df)
                            high_risk = len(final_df[final_df['risk_level'] == 'High'])
                            c1.metric("Total Customers", total_customers)
                            c2.metric("High Risk", high_risk)
                            c3.metric("High Risk %", f"{(high_risk/total_customers):.1%}")
                            
                            st.dataframe(final_df)
                            
                            csv = final_df.to_csv(index=False).encode('utf-8')
                            st.download_button(
                                label="Download results as CSV",
                                data=csv,
                                file_name="bank_churn_results.csv",
                                mime="text/csv",
                            )
                        else:
                            st.error(f"API Error: {response.text}")
        except Exception as e:
            st.error(f"Error processing file: {e}")

# --- TAB 2: DRIFT MONITORING ---
with tab2:
    st.header("Data Drift Detection")
    st.write("Compare development data with production data to detect performance decay.")
    
    threshold = st.slider("Drift Threshold (p-value)", 0.01, 0.10, 0.05, 0.01)
    
    if st.button("Check for Drift"):
        with st.spinner("Calculating Kolmogorov-Smirnov statistics..."):
            try:
                response = requests.post(f"{api_base_url}/drift/check", params={"threshold": threshold})
                if response.status_code == 200:
                    drift_data = response.json()
                    st.success("Drift analysis complete!")
                    
                    col_a, col_b = st.columns(2)
                    col_a.metric("Features Analyzed", drift_data['features_analyzed'])
                    col_b.metric("Features Drifted", drift_data['features_drifted'], delta_color="inverse")
                    
                    if drift_data['features_drifted'] > 0:
                        st.warning("⚠️ Warning: Model performance may be declining due to data drift.")
                    else:
                        st.balloons()
                        st.info("Everything looks stable. No significant drift detected.")
                else:
                    st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
            except Exception as e:
                st.error(f"Could not connect to API: {e}")

# --- FOOTER ---
st.markdown("---")
st.caption("Built with Streamlit & FastAPI | MLOps Workshop 2026")
