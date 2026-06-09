import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import multivariate_normal
import smtplib
from email.message import EmailMessage
import os

# --- APP CONFIGURATION ---
st.set_page_config(page_title="SME Fraud Guard", layout="wide")

st.title("🛡️ SME Fraud Guard: Women-Owned Business Protection")
st.markdown("""
    This dashboard uses **Unsupervised Anomaly Detection** to identify suspicious transactions 
    that deviate from your business's normal financial patterns.
""")

# --- EMAIL ALERT FUNCTION ---
def send_email_alert(amount, risk_score):
    # Credentials
    SENDER_EMAIL = "YOUR MAIL HERE" 
    SENDER_PASSWORD = "YOUR PASSWORD HERE" 
    RECIPIENT_EMAIL = "YOUR MAIL HERE"

    msg = EmailMessage()
    msg.set_content(f"⚠️ URGENT FRAUD ALERT\n\nA suspicious transaction of ${amount} was detected.\nRisk Score: {risk_score}/100.")
    msg['Subject'] = f"🚨 SME Guard Alert: Suspicious ${amount} Detected"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECIPIENT_EMAIL

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp.send_message(msg)
        return True
    except Exception as e:
        st.error(f"Error sending email: {e}")
        return False

# --- MODEL LOGIC ---
def detect_anomalies(df, threshold_percentile=0.5):
    # Selected features for SME context
    features = ['V4', 'V11', 'V12', 'V14', 'V16', 'V17', 'V18', 'V19', 'Amount']
    
    if not all(col in df.columns for col in features):
        st.error("Missing required columns in CSV.")
        return None

    X = df[features]
    
    # Calculate Mean and Covariance
    mu = X.mean(axis=0)
    sigma = X.cov()
    
    # Fit Gaussian Distribution
    model = multivariate_normal(mean=mu, cov=sigma, allow_singular=True)
    p = model.pdf(X)
    
    # Flag anomalies
    epsilon = np.percentile(p, threshold_percentile)
    # Log scale for better visualization
    df['Risk_Score'] = -np.log(p + 1e-10) 
    
    # Scale Risk Score for human readability (0-100)
    rs_min, rs_max = df['Risk_Score'].min(), df['Risk_Score'].max()
    df['Risk_Score_Display'] = ((df['Risk_Score'] - rs_min) / (rs_max - rs_min) * 100).round(1)
    
    df['Status'] = np.where(p < epsilon, '⚠️ HIGH RISK', '✅ NORMAL')
    return df

# --- SIDEBAR: DATA LOADING ---
st.sidebar.header("Upload Transaction Data")
uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=["csv"])

# --- MAIN DASHBOARD ---
if uploaded_file is not None:
    data = pd.read_csv(uploaded_file)
    
    # Sampling for performance if file is massive
    if len(data) > 50000:
        data = data.sample(50000, random_state=42)

    with st.spinner('Analyzing financial patterns...'):
        results = detect_anomalies(data)
    
    if results is not None:
        # Metrics Row
        col1, col2, col3 = st.columns(3)
        total_tx = len(results)
        risky_df = results[results['Status'] == '⚠️ HIGH RISK']
        flagged_tx = len(risky_df)
        
        col1.metric("Total Transactions", total_tx)
        col2.metric("Flagged for Review", flagged_tx, delta=f"{flagged_tx/total_tx:.2%}", delta_color="inverse")
        col3.metric("System Status", "Active", "Secured")

        # Risk Table and Email Alert Button
        st.subheader("Transaction Risk Analysis")
        
        c1, c2 = st.columns([2, 1])
        with c1:
            st.dataframe(results[['Time', 'Amount', 'Status', 'Risk_Score_Display']].sort_values(by='Risk_Score_Display', ascending=False).head(20), width=1000)
        
        with c2:
            st.write("### 🚨 Actions")
            if flagged_tx > 0:
                if st.button("📩 Send Alert to Owner"):
                    # Get the highest risk transaction
                    top_threat = risky_df.sort_values(by='Risk_Score', ascending=False).iloc[0]
                    if send_email_alert(top_threat['Amount'], top_threat['Risk_Score_Display']):
                        st.success("Email Alert Sent!")
            else:
                st.info("No high-risk anomalies detected.")

        # Visualization
        st.subheader("Visualizing Business Anomalies")
        fig, ax = plt.subplots(figsize=(10, 4))
        # Remove emojis for plot legend to avoid font errors
        results_plot = results.copy()
        results_plot['Status'] = results_plot['Status'].str.replace('✅ ', '').str.replace('⚠️ ', '')
        
        sns.scatterplot(data=results_plot, x='Time', y='Amount', hue='Status', 
                        palette={'NORMAL': 'blue', 'HIGH RISK': 'red'}, alpha=0.6)
        plt.title("Transaction Amount over Time (Red = Flagged Anomalies)")
        st.pyplot(fig)

else:
    st.info("Please upload a CSV file in the sidebar to begin the fraud analysis.")
    st.image("https://via.placeholder.com/800x400.png?text=Waiting+for+Transaction+Data")

# --- FOOTER ---
st.divider()
st.caption("Designed to empower Women-Owned SMEs with enterprise-grade security.")