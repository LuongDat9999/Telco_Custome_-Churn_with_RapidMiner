import streamlit as st
import pandas as pd
import plotly.express as px
import subprocess

from getdata import (
    get_all_data,
    get_filtered_data,
    get_contract_types,
    get_churn_by_contract,
    get_churn_by_tenure,
    insert_data_to_sql,
    get_all_pre_result,
    save_info_predict_churn,
    get_predict_churn,
)


def format_dataframe_display(df):
    """Format the dataframe for better display in Streamlit"""
    # Create a copy to avoid modifying the original
    display_df = df.copy()
    # Convert boolean columns to Yes/No for better display
    for col in display_df.select_dtypes(include=['bool']).columns:
        display_df[col] = display_df[col].map({True: 'Yes', False: 'No'})

    # Format float columns to show 2 decimal places
    for col in ['MonthlyCharges', 'TotalCharges']:
        if col in display_df.columns:
            display_df[col] = display_df[col].round(2)
    return display_df


def create_churn_metrics(filtered_data):
    """Create and display summary metrics for churn data"""
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Customers", len(filtered_data))

    with col2:
        churn_count = len(filtered_data[filtered_data['Churn'] == 'Yes'])
        st.metric("Customers Churned", churn_count)

    with col3:
        churn_rate = (churn_count / len(filtered_data)) * 100 if len(filtered_data) > 0 else 0
        st.metric("Churn Rate", f"{churn_rate:.2f}%")


def create_tab_churn_analysis(filtered_data):
    """Create visualizations for the Churn Analysis tab"""
    col1, col2 = st.columns(2)

    # Churn by contract type
    with col1:
        contract_churn = get_churn_by_contract()
        if not contract_churn.empty:
            fig = px.bar(
                contract_churn,
                x='Contract',
                y='ChurnRate',
                color='Contract',
                title='Churn Rate by Contract Type',
                labels={'ChurnRate': 'Churn Rate (%)', 'Contract': 'Contract Type'}
            )
            st.plotly_chart(fig, use_container_width=True)

    # Churn by tenure
    with col2:
        tenure_churn = get_churn_by_tenure()
        if not tenure_churn.empty:
            fig = px.line(
                tenure_churn,
                x='TenureBucket',
                y='ChurnRate',
                markers=True,
                title='Churn Rate by Tenure',
                labels={'ChurnRate': 'Churn Rate (%)', 'TenureBucket': 'Tenure'}
            )
            st.plotly_chart(fig, use_container_width=True)

    # Payment method and churn
    if 'PaymentMethod' in filtered_data.columns and 'Churn' in filtered_data.columns:
        payment_churn = filtered_data.groupby('PaymentMethod')['Churn'].value_counts().unstack().fillna(0)
        if not payment_churn.empty and 'Yes' in payment_churn.columns and 'No' in payment_churn.columns:
            fig = px.bar(
                payment_churn.reset_index(),
                x='PaymentMethod',
                y=['Yes', 'No'],
                title='Churn by Payment Method',
                barmode='group',
                labels={'value': 'Number of Customers', 'PaymentMethod': 'Payment Method', 'variable': 'Churned'}
            )
            st.plotly_chart(fig, use_container_width=True)


def create_tab_demographics(filtered_data):
    """Create visualizations for the Customer Demographics tab"""
    col1, col2 = st.columns(2)

    # Gender distribution
    with col1:
        if 'gender' in filtered_data.columns:
            fig = px.pie(
                filtered_data,
                names='gender',
                title='Gender Distribution',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

    # Senior Citizen distribution
    with col2:
        if 'SeniorCitizen' in filtered_data.columns:
            senior_counts = filtered_data['SeniorCitizen'].map({1: 'Senior', 0: 'Non-Senior'}).value_counts()
            fig = px.pie(
                names=senior_counts.index,
                values=senior_counts.values,
                title='Senior Citizen Distribution',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

    # Partner and Dependents
    if 'Partner' in filtered_data.columns and 'Dependents' in filtered_data.columns:
        partner_dependent = pd.crosstab(filtered_data['Partner'], filtered_data['Dependents'])
        if not partner_dependent.empty and 'No' in partner_dependent.columns and 'Yes' in partner_dependent.columns:
            fig = px.bar(
                partner_dependent.reset_index(),
                x='Partner',
                y=['No', 'Yes'],
                title='Partner vs Dependents',
                barmode='group',
                labels={'value': 'Count', 'Partner': 'Has Partner', 'variable': 'Has Dependents'}
            )
            st.plotly_chart(fig, use_container_width=True)


def create_tab_service_usage(filtered_data):
    """Create visualizations for the Service Usage tab"""
    col1, col2 = st.columns(2)

    # Internet Service
    with col1:
        if 'InternetService' in filtered_data.columns:
            internet_counts = filtered_data['InternetService'].value_counts()
            fig = px.pie(
                names=internet_counts.index,
                values=internet_counts.values,
                title='Internet Service Types',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

    # Phone Service
    with col2:
        if 'PhoneService' in filtered_data.columns:
            phone_counts = filtered_data['PhoneService'].value_counts()
            fig = px.pie(
                names=phone_counts.index,
                values=phone_counts.values,
                title='Phone Service',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

    # Additional services
    service_columns = [
        'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
        'TechSupport', 'StreamingTV', 'StreamingMovies'
    ]

    # Check which service columns are available in the data
    available_service_columns = [col for col in service_columns if col in filtered_data.columns]

    if available_service_columns:
        service_data = []
        for col in available_service_columns:
            service_counts = filtered_data[col].value_counts()
            for value, count in service_counts.items():
                service_data.append({
                    'Service': col,
                    'Status': value,
                    'Count': count
                })

        service_df = pd.DataFrame(service_data)
        fig = px.bar(
            service_df,
            x='Service',
            y='Count',
            color='Status',
            title='Additional Services Distribution',
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True)

def display_main_interface():
    """Display the main interface with data table and visualizations"""
    st.title("Telco Customer Churn Analyst")

    col1, col2 = st.columns(2)
    with col1:
        # Get filter parameters
        customer_id = st.text_input("Customer ID")

    with col2:
        contract_types = ["All"] + get_contract_types()
        contract_type = st.selectbox("Contract Type", contract_types)

    # Yearly charges range filter
    data = get_all_data()
    if not data.empty and 'MonthlyCharges' in data.columns:
        yearly_charges = data['MonthlyCharges'] * 12
        min_charge = float(yearly_charges.min())
        max_charge = float(yearly_charges.max())

        yearly_charge_range = st.slider(
            "Yearly Charges Range ($)",
            min_value=min_charge,
            max_value=max_charge,
            value=(min_charge, max_charge)
        )
        min_yearly_charges, max_yearly_charges = yearly_charge_range
    else:
        min_yearly_charges, max_yearly_charges = None, None

    # Apply filters and get filtered data
    filtered_data = get_filtered_data(
        customer_id,
        min_yearly_charges,
        max_yearly_charges,
        contract_type
    )

    # Format data for display
    if not filtered_data.empty:
        # Hiển thị dữ liệu
        display_data = format_dataframe_display(filtered_data)

        # Display summary metrics
        create_churn_metrics(filtered_data)

        # Display filtered data table with pagination
        st.subheader("Customer Data")

        st.dataframe(display_data, use_container_width=True, height=300)

        # Hiển thị thông tin về MonthlyCharges và TotalCharges nếu có dữ liệu
        if not display_data.empty:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Monthly Charges:** ${display_data['MonthlyCharges'].mean():.2f} (average)")
            with col2:
                st.markdown(f"**Total Charges:** ${display_data['TotalCharges'].mean():.2f} (average)")

        # Visualizations section
        st.header("Visualizations")

        # Create tabs for different visualizations
        tab1, tab2, tab3 = st.tabs(["Churn Analysis", "Customer Infor", "Service Usage"])

        with tab1:
            create_tab_churn_analysis(filtered_data)

        with tab2:
            create_tab_demographics(filtered_data)

        with tab3:
            create_tab_service_usage(filtered_data)

    else:
        st.warning("No data available with the selected filters.")

def connect_to_rapid_file():
    # Đường dẫn đến RapidMiner Studio (hoặc RapidMiner Server nếu cần)
    RAPIDMINER_PATH = "/Applications/AI Studio 2025.0.0.app/Contents/Resources/RapidMiner-Studio/scripts/ai-studio-batch.sh"
    PROCESS_NAME = "/Users/luongdat/Downloads/file_predict.rmp"
    subprocess.run([RAPIDMINER_PATH, "-f", PROCESS_NAME], stdout=subprocess.DEVNULL, text=True, check=True)

def connect_to_rapid():
    # Đường dẫn đến RapidMiner Studio (hoặc RapidMiner Server nếu cần)
    RAPIDMINER_PATH = "/Applications/AI Studio 2025.0.0.app/Contents/Resources/RapidMiner-Studio/scripts/ai-studio-batch.sh"
    PROCESS_NAME = "/Users/luongdat/Downloads/final_pro_predict.rmp"
    result = subprocess.run([RAPIDMINER_PATH, "-f", PROCESS_NAME], stdout=subprocess.DEVNULL, text=True, check=True)

    result.stdout
    st.success("RapidMiner đã chạy thành công!")
def display_prediction_interface():
    """Display the churn prediction interface"""
    st.title("Churn Prediction System")

    # Layout with two columns
    col1, col2 = st.columns([2, 1])

    with col1:
        # Create Contract dropdown
        contract_types = ["Month-to-month", "One year", "Two year"]
        selected_contract = st.selectbox("Contract Type:", contract_types)

        # Create MonthlyCharges input
        monthly_charges = st.number_input(
            "Monthly Charges:",
            min_value=0.0,
            max_value=20000.0,
            step=1.0,
            format="%.2f"
        )

        # Add prediction button
        if st.button("Churn Prediction"):
            # Validate inputs
            if not selected_contract or monthly_charges <= 0:
                st.error("Please select a contract type and enter valid monthly charges.")
            else:
                # Save data
                success = save_info_predict_churn(selected_contract, monthly_charges)

                if success:

                    # Predict in MapidMiner
                    connect_to_rapid()
                    # Get prediction result
                    result_predic = get_predict_churn()

                    # Display prediction result
                    if not result_predic.empty:
                        prediction = result_predic.iloc[0]['prediction(Churn)']

                        # Set color based on prediction
                        if prediction == 'Yes':
                            result_color = "red"
                            message = "⚠️ High risk of churning!"
                        else:
                            result_color = "green"
                            message = "✅ Low risk of churning!"

                        # Display prediction result in a box
                        st.markdown(f"""
                        <div style="padding: 20px;
                                    background-color: {result_color};
                                    color: white;
                                    border-radius: 10px;
                                    margin-top: 20px;
                                    text-align: center;">
                            <h3>Prediction Result</h3>
                            <h2>Churn: {prediction}</h2>
                            <p>{message}</p>
                            <p>Contract: {result_predic.iloc[0]['Contract']}</p>
                            <p>Monthly Charges: ${result_predic.iloc[0]['MonthlyCharges']:.2f}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.error("Could not retrieve prediction result. Please try again.")
                else:
                    st.error("Failed to save prediction data.")


def validate_file(df):
    required_columns = [
        "gender", "SeniorCitizen", "Partner", "Dependents", "tenure", "PhoneService",
        "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
        "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies",
        "Contract", "PaperlessBilling", "PaymentMethod", "MonthlyCharges", "TotalCharges"
    ]

    # Kiểm tra xem tất cả các cột bắt buộc có trong DataFrame không
    if not all(col in df.columns for col in required_columns):
        return False, "❌ File không đúng định dạng, thiếu một số cột bắt buộc!"

    # Kiểm tra kiểu dữ liệu
    try:
        df["SeniorCitizen"] = df["SeniorCitizen"].astype(int)
        df["tenure"] = df["tenure"].astype(int)
        df["MonthlyCharges"] = df["MonthlyCharges"].astype(float)
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors='coerce')  # Chuyển đổi, bỏ giá trị không hợp lệ
        if df["TotalCharges"].isnull().sum() > 0:
            return False, "❌ File chứa giá trị TotalCharges không hợp lệ!"
    except Exception as e:
        return False, f"❌ Lỗi kiểu dữ liệu: {e}"

    return True, "✅ File hợp lệ!"

def display_prediction_file():
    st.title("Churn Prediction")
    st.header("Upload file CSV")
    uploaded_file = st.file_uploader("Choose file CSV", type=["csv"])

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        is_valid, message = validate_file(df)
        st.info(message)



        if is_valid:
            if st.button("📤 Prediction"):
                insert_data_to_sql(df)

                connect_to_rapid_file()
                st.success("Prediction Successfully")

                # Kết nối và tải dữ liệu
                df_resul = get_all_pre_result()
                st.subheader("📋 Dữ liệu sau khi dự đoán:")
                st.dataframe(df_resul)

def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="Telco Customer Churn Analysis",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Create tabs for main sections of the app
    tab1, tab2 = st.tabs(["Data Analysis", "Churn Prediction File csv"])

    with tab1:
        display_main_interface()

    with tab2:
        display_prediction_file()

if __name__ == "__main__":
    main()