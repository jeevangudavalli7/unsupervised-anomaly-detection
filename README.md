# SME Fraud Guard (Streamlit)

**SME Fraud Guard: Women-Owned Business Protection** is a Streamlit dashboard that uses **unsupervised anomaly detection** to flag suspicious financial transactions that deviate from the business’s typical patterns.

## What it does
- Upload a **CSV** of transactions.
- Runs an **unsupervised Gaussian anomaly detection** model (multivariate normal) on selected features.
- Computes:
  - `Risk_Score` (log-scaled)
  - `Risk_Score_Display` (0–100)
  - `Status` (`✅ NORMAL` or `⚠️ HIGH RISK`)
- Displays:
  - Summary metrics
  - Top 20 highest-risk transactions
  - Scatter plot (transaction `Time` vs `Amount`, red = flagged)
- Optional: send an email alert for the single highest-risk transaction.

## Requirements
Install dependencies:

```bash
pip install -r requirements.txt
```

Dependencies (from `requirements.txt`):
- streamlit
- pandas
- numpy
- matplotlib
- seaborn
- scipy

## Run the app
```bash
python -m streamlit run app.py
```
Then open the local URL shown in the terminal (typically `http://localhost:8501`).

## Input CSV format
The app expects these columns to exist in the uploaded CSV:

### Required feature columns for detection
- `V4`
- `V11`
- `V12`
- `V14`
- `V16`
- `V17`
- `V18`
- `V19`
- `Amount`

### Required for display/plotting
- `Time` (used for the table and the scatter plot)

## Email alert (optional)
The app includes a `send_email_alert(amount, risk_score)` function.

**You must edit `app.py`** before using it:
- Set `SENDER_EMAIL`
- Set `SENDER_PASSWORD`
- Set `RECIPIENT_EMAIL`

It currently uses:
- SMTP: `smtp.gmail.com`
- Port: `465`
- SSL: `SMTP_SSL`

## Notes / limitations
- This is an **unsupervised** approach: there are no labeled “fraud” examples.
- Results depend heavily on whether your dataset columns match expected names and scales.
- For best results, ensure your uploaded data represents the normal behavior you want to model.

## Files
- `app.py` — Streamlit UI + anomaly detection logic
- `creditcard.csv` — sample data included with the project
- `requirements.txt` — Python dependencies

