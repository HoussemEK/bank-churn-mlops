# Bank Churn Prediction MLOps Project

This project implements an end-to-end MLOps pipeline to predict bank customer churn. It includes a FastAPI backend, a Streamlit frontend, automated Azure deployment, and data drift monitoring.

## 🚀 Quick Start (Local)

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the API**:
   ```bash
   uvicorn app.main:app --reload
   ```
   *Access Swagger UI at: http://localhost:8000/docs*

3. **Run the Dashboard**:
   ```bash
   python -m streamlit run streamlit_app.py
   ```

## ☁️ Azure Deployment

We use **Azure Container Apps** for hosting and **GitHub Actions** for CI/CD.

### Automated Setup
Run the deployment script (use Git Bash/WSL on Windows):
```bash
chmod +x deploy_azure.sh
./deploy_azure.sh
```

## 📊 Features
- **FastAPI Backend**: High-performance API for churn predictions.
- **Streamlit UI**: Premium dark-themed dashboard for individual and batch testing.
- **Drift Detection**: Automatic monitoring for model performance decay using KS tests.
- **CI/CD**: Automated testing and deployment whenever you push to GitHub.

## 📁 Project Structure
- `app/`: FastAPI application and drift detection logic.
- `model/`: Trained scikit-learn model (`.pkl`).
- `data/`: Reference and production datasets.
- `tests/`: Automated test suite.
- `streamlit_app.py`: Frontend dashboard.
- `deploy_azure.sh`: Infrastructure-as-code deployment script.

