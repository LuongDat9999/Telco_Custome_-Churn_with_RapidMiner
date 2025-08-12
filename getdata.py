import pandas as pd
from sqlalchemy import create_engine, text
import urllib.parse
import streamlit as st


# Create SQLAlchemy engine with proper timeout and connection settings
@st.cache_resource(ttl=3600)  # Cache for 1 hour max
def get_db_engine():
    try:
        driver = "ODBC Driver 17 for SQL Server"
        server = "localhost"
        database = "Demo_Rapid"
        username = "sa"
        password = urllib.parse.quote_plus("luongdat123@A")  # Properly encode password

        connection_string = f"mssql+pyodbc://{username}:{password}@{server}/{database}?driver={urllib.parse.quote_plus(driver)}&TrustServerCertificate=yes"
        engine = create_engine(connection_string, pool_pre_ping=True, pool_recycle=3600)
        return engine
    except Exception as e:
        st.error(f"🔴 Database connection error: {e}")
        return None


@st.cache_data(ttl=600)  # Cache for 10 minutes
def get_all_data():
    """Retrieve all data from the Result_Data table"""
    engine = get_db_engine()
    if engine:
        query = "SELECT * FROM [dbo].[Result_Data]"
        try:
            df = pd.read_sql(query, engine)
            return df
        except Exception as e:
            st.error(f"Error fetching data: {e}")
    return pd.DataFrame()


def get_filtered_data(customer_id=None, min_yearly_charges=None, max_yearly_charges=None, contract_type=None):
    """
    Retrieve filtered data based on customer ID, yearly charges range, and contract type
    """
    engine = get_db_engine()
    if engine:
        # Start building the query
        query = "SELECT * FROM [dbo].[Result_Data] WHERE 1=1"
        params = {}

        # Add filters based on provided parameters
        if customer_id:
            query += " AND CustomerID LIKE :customer_id"
            params['customer_id'] = f"%{customer_id}%"

        if min_yearly_charges is not None:
            query += " AND MonthlyCharges * 12 >= :min_charges"
            params['min_charges'] = min_yearly_charges

        if max_yearly_charges is not None:
            query += " AND MonthlyCharges * 12 <= :max_charges"
            params['max_charges'] = max_yearly_charges

        if contract_type and contract_type != "All":
            query += " AND Contract = :contract"
            params['contract'] = contract_type

        # Execute with SQLAlchemy parameterization
        try:
            return pd.read_sql(text(query), engine, params=params)
        except Exception as e:
            st.error(f"Error filtering data: {e}")
    return pd.DataFrame()


@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_contract_types():
    """Get all unique contract types for the filter dropdown"""
    engine = get_db_engine()
    if engine:
        query = "SELECT DISTINCT Contract FROM [dbo].[Result_Data] ORDER BY Contract"
        try:
            df = pd.read_sql(query, engine)
            return df['Contract'].tolist()
        except Exception as e:
            st.error(f"Error fetching contract types: {e}")
    return []


@st.cache_data(ttl=600)  # Cache for 10 minutes
def get_churn_by_contract():
    """Get churn data grouped by contract type"""
    engine = get_db_engine()
    if engine:
        query = """
        SELECT 
            Contract,
            COUNT(*) as TotalCustomers,
            SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) as ChurnedCustomers,
            CAST(SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as DECIMAL(10,2)) as ChurnRate
        FROM [dbo].[Result_Data]
        GROUP BY Contract
        ORDER BY ChurnRate DESC
        """
        try:
            return pd.read_sql(query, engine)
        except Exception as e:
            st.error(f"Error fetching churn by contract data: {e}")
    return pd.DataFrame()


@st.cache_data(ttl=600)  # Cache for 10 minutes
def get_churn_by_tenure():
    """Get churn data grouped by tenure buckets"""
    engine = get_db_engine()
    if engine:
        query = """
        SELECT 
            CASE 
                WHEN tenure <= 12 THEN '0-12 months'
                WHEN tenure <= 24 THEN '13-24 months'
                WHEN tenure <= 36 THEN '25-36 months'
                WHEN tenure <= 48 THEN '37-48 months'
                WHEN tenure <= 60 THEN '49-60 months'
                ELSE '61+ months'
            END as TenureBucket,
            COUNT(*) as TotalCustomers,
            SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) as ChurnedCustomers,
            CAST(SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as DECIMAL(10,2)) as ChurnRate
        FROM [dbo].[Result_Data]
        GROUP BY CASE 
                WHEN tenure <= 12 THEN '0-12 months'
                WHEN tenure <= 24 THEN '13-24 months'
                WHEN tenure <= 36 THEN '25-36 months'
                WHEN tenure <= 48 THEN '37-48 months'
                WHEN tenure <= 60 THEN '49-60 months'
                ELSE '61+ months'
            END
        ORDER BY MIN(tenure)
        """
        try:
            return pd.read_sql(query, engine)
        except Exception as e:
            st.error(f"Error fetching churn by tenure data: {e}")
    return pd.DataFrame()


def save_info_predict_churn(selected_contract, monthly_charges):
    """Save prediction input data to database"""
    engine = get_db_engine()
    if engine:
        try:
            with engine.connect() as conn:
                insert_query = """
                INSERT INTO [dbo].[TelcoCustomerChurnData]
                (Contract, MonthlyCharges, Churn)
                VALUES (:contract, :charges, NULL)
                """
                conn.execute(text(insert_query), {"contract": selected_contract, "charges": monthly_charges})
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Error saving prediction data: {e}")
    return False


def get_predict_churn():
    """Get the latest prediction result"""
    engine = get_db_engine()
    if engine:
        result_query = """
        SELECT TOP 1 t1.[prediction(Churn)], t1.ID, t2.Contract, t2.MonthlyCharges
        FROM dbo.TelcoCustomerChurnPredict t1
        JOIN dbo.TelcoCustomerChurnData t2 ON t1.ID = t2.ID
        ORDER BY t1.IdPre DESC
        """
        try:
            result_df = pd.read_sql(result_query, engine)
            return result_df
        except Exception as e:
            st.error(f"Error fetching prediction results: {e}")
    return pd.DataFrame()

def insert_data_to_sql(df):
    engine = get_db_engine()
    if engine:
        try:
            with engine.begin() as conn:  # dùng begin() để tự commit
                insert_query = '''
                    INSERT INTO Churn_Data
                    (gender, SeniorCitizen, Partner, Dependents, tenure, PhoneService , MultipleLines, InternetService, OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies, Contract, PaperlessBilling, PaymentMethod, MonthlyCharges, TotalCharges) 
                    VALUES (:gender, :SeniorCitizen, :Partner, :Dependents, :tenure, :PhoneService , :MultipleLines, :InternetService, :OnlineSecurity, :OnlineBackup, :DeviceProtection, :TechSupport, :StreamingTV, :StreamingMovies, :Contract, :PaperlessBilling, :PaymentMethod, :MonthlyCharges, :TotalCharges)
                '''

                # Chuyển DataFrame thành list of dicts
                data = df.to_dict(orient='records')  # ✅ dạng [{'gender': ..., ...}, {...}, ...]

                conn.execute(text(insert_query), data)
                return True
        except Exception as e:
            st.error(f"Error saving prediction data: {e}")
    return False



def get_all_pre_result():
    engine = get_db_engine()
    if engine is None:
        return pd.DataFrame()

    query = "SELECT * FROM Result_Data"

    try:
        df = pd.read_sql(query, con=engine)
        return df
    except Exception as e:
        st.error(f"Lỗi khi tải dữ liệu: {e}")
        return pd.DataFrame()

