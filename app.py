import streamlit as st
import pandas as pd
import os

# ڈیٹا فائلز کے نام (جہاں آپ کا ڈیٹا سیو ہوگا)
CUSTOMERS_FILE = "customers.csv"
PAYMENTS_FILE = "payments.csv"

# اگر فائلز پہلے سے نہیں بنی ہوئیں تو نئی بنا دیں
if not os.path.exists(CUSTOMERS_FILE):
    pd.DataFrame(columns=["Customer_ID", "Name", "Project", "Total_Deal", "Advance"]).to_csv(CUSTOMERS_FILE,
                                                                                             index=False)

if not os.path.exists(PAYMENTS_FILE):
    pd.DataFrame(columns=["Customer_ID", "Amount_Paid", "Date"]).to_csv(PAYMENTS_FILE, index=False)


# فنکشن: ڈیٹا لوڈ کرنے کے لیے
def load_data(file):
    return pd.read_csv(file)


# فنکشن: ڈیٹا سیو کرنے کے لیے
def save_data(df, file):
    df.to_csv(file, index=False)


# سافٹ ویئر کا ہیڈنگ
st.title("🏗️ رئیل اسٹیٹ اینڈ کنسٹرکشن کھاتہ")

# سائیڈ بار مینو
menu = st.sidebar.selectbox("مینو سلیکٹ کریں", ["نیا کسٹمر ایڈ کریں", "قسط / کیش جمع کریں", "کھاتہ دیکھیں"])

customers_df = load_data(CUSTOMERS_FILE)
payments_df = load_data(PAYMENTS_FILE)

# ----------------- 1. نیا کسٹمر ایڈ کریں -----------------
if menu == "نیا کسٹمر ایڈ کریں":
    st.header("👤 نیا کسٹمر رجسٹر کریں")

    with st.form("customer_form"):
        name = st.text_input("کسٹمر کا نام")
        project = st.text_input("کام کی نوعیت (مثلاً: لینٹر، گرے اسٹرکچر)")
        total_deal = st.number_input("کل طے شدہ رقم (Total Deal)", min_value=0, step=1000)
        advance = st.number_input("ایڈوانس کیش (Advance Paid)", min_value=0, step=1000)

        submitted = st.form_submit_button("ریکارڈ سیو کریں")

        if submitted and name:
            # نیا ID جنریٹ کرنا
            cust_id = len(customers_df) + 1
            new_cust = pd.DataFrame([[cust_id, name, project, total_deal, advance]], columns=customers_df.columns)
            customers_df = pd.concat([customers_df, new_cust], ignore_index=True)
            save_data(customers_df, CUSTOMERS_FILE)
            st.success(f"اکاؤنٹ بن گیا! کسٹمر ID: {cust_id}")

# ----------------- 2. قسط جمع کریں -----------------
elif menu == "قسط / کیش جمع کریں":
    st.header("💰 قسط یا کیش جمع کریں")

    if customers_df.empty:
        st.warning("پہلے کوئی کسٹمر ایڈ کریں!")
    else:
        # کسٹمرز کی لسٹ دکھانا سلیکشن کے لیے
        cust_options = {f"{row['Name']} (ID: {row['Customer_ID']})": row['Customer_ID'] for _, row in
                        customers_df.iterrows()}
        selected_cust = st.selectbox("کسٹمر سلیکٹ کریں", list(cust_options.keys()))
        cust_id = cust_options[selected_cust]

        with st.form("payment_form"):
            amount = st.number_input("جمع کی جانے والی رقم (Cash Received)", min_value=0, step=1000)
            date = st.date_input("تاریخ")

            submitted = st.form_submit_button("رقم جمع کریں")

            if submitted and amount > 0:
                new_payment = pd.DataFrame([[cust_id, amount, str(date)]], columns=payments_df.columns)
                payments_df = pd.concat([payments_df, new_payment], ignore_index=True)
                save_data(payments_df, PAYMENTS_FILE)
                st.success("رقم کامیابی سے کھاتے میں جمع ہو گئی ہے!")

# ----------------- 3. کھاتہ دیکھیں -----------------
elif menu == "کھاتہ دیکھیں":
    st.header("📊 گاہکوں کا لائیو کھاتہ اور بقایا جات")

    if customers_df.empty:
        st.info("ابھی تک کوئی ریکارڈ موجود نہیں ہے۔")
    else:
        # ہر کسٹمر کا حساب کتاب لگانا
        report_list = []
        for _, row in customers_df.iterrows():
            c_id = row['Customer_ID']
            # اس کسٹمر کی ٹوٹل قسطیں پلس کرنا
            cust_payments = payments_df[payments_df['Customer_ID'] == c_id]['Amount_Paid'].sum()

            total_paid = row['Advance'] + cust_payments
            remaining = row['Total_Deal'] - total_paid

            report_list.append({
                "کسٹمر ID": c_id,
                "نام": row['Name'],
                "کام / پروجیکٹ": row['Project'],
                "کل قیمت": f"{row['Total_Deal']:,}",
                "ایڈوانس": f"{row['Advance']:,}",
                "ٹوٹل اقساط": f"{cust_payments:,}",
                "ٹوٹل وصول": f"{total_paid:,}",
                "باقی رقم (Remaining)": f"{remaining:,}"
            })

        report_df = pd.DataFrame(report_list)
        st.dataframe(report_df, use_container_width=True)