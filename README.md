# Telco Customer Churn Prediction using RapidMiner, SQL Server & Streamlit

## 📌 Introduction
This project builds an intelligent system to **predict customer churn** in the telecommunications sector using **RapidMiner**, **SQL Server**, and a **Python Streamlit web interface**.  
By analyzing customers’ **Monthly Charges** and **Contract Type**, the system identifies those most likely to leave, enabling companies to take preventive action.

The project was developed as part of a **Big Data** course at HUFLIT University.

---

## 🚀 Features
- **Data preprocessing** and **model training** in RapidMiner with **Decision Tree (Gain Ratio)**.
- **SQL Server integration** for storing raw and predicted data.
- **Streamlit web app** with:
  - Customer search and filtering.
  - Data visualization (demographics, service usage, churn analysis).
  - CSV file upload for batch predictions.
- **MapReduce-inspired processing** for filtering and predictions.
- Accuracy: **72.11%** (Decision Tree model).

---

## 🏗 System Architecture
![System Architecture](img/hệ%20thống%20dự%20đoán%20bằng%20Rapid%20Miner%20kết%20hợp%20SQL.png)
![Prediction TaskTracker](img/Prediction%20TaskTracker.png.png)
![Streamlit JobTracker](img/Streamlit%20JobTracker.png)

**Components:**
- **Front-end:** Streamlit UI for data search, statistics, and predictions.
- **Back-end:** SQL Server for data storage; Python (PyODBC + SQLAlchemy) for database interaction.
- **Modeling:** RapidMiner Studio for preprocessing, model training, and prediction.
- **ETL Process:** Data flows between SQL Server ↔ RapidMiner ↔ Streamlit.

---

## 📊 Dataset
- **Source:** `WA_Fn-UseC_-Telco-Customer-Churn.csv`
- **Size:** 7043 records, 21 attributes.
- **Key Features Used for Prediction:**
  - `MonthlyCharges` (numeric)
  - `Contract` (categorical: Month-to-month, One year, Two year)
- **Target Variable:** `Churn` (Yes/No)

---

## 🔍 Methodology
1. **Data Preprocessing (RapidMiner)**
   - Selected key attributes.
   - Discretized `MonthlyCharges` into Low, Medium, High.
   - Assigned roles: `Churn` as label, others as regular attributes.
   - Split dataset (80% train, 20% test).
   
2. **Model Training**
   - Algorithm: **Decision Tree (Gain Ratio)**.
   - Evaluation metrics: Accuracy, Precision, Recall.

3. **SQL Server Storage**
   - `Churn_Data`: Temporary input data.
   - `Result_Data`: Prediction results.

4. **Streamlit Web App**
   - Data filtering (Customer ID, Contract, Yearly Charges).
   - Visualization (Plotly charts for churn analysis, demographics, service usage).
   - CSV upload → store in `Churn_Data` → RapidMiner batch prediction → store in `Result_Data`.

----
## 📈 Results
- Accuracy: 72.11%
- Precision (Yes class): 44.63%
- Recall (Yes class): 21.12%
- Observation: Lower precision & recall due to dataset imbalance (majority "No" class).
---

## ⚙ Installation

### Prerequisites
- Python 3.10+
- SQL Server
- RapidMiner Studio (Altair AI Studio 2025.0.1)
- PyCharm / IDE for Python
- Streamlit

### Python Dependencies
  Install required packages:
  ```bash
  pip install -r requirements.txt


