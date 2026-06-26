import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# ======================
# DATABASE SETUP
# ======================
conn = sqlite3.connect("service.db", check_same_thread=False)
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    code TEXT,
    phone TEXT,
    address TEXT,
    model TEXT,
    install_date TEXT,
    warranty_from TEXT,
    warranty_to TEXT,
    contract_from TEXT,
    contract_to TEXT
)''')

c.execute('''CREATE TABLE IF NOT EXISTS service_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    date TEXT,
    visit_type TEXT,
    work_details TEXT,
    parts TEXT,
    amount REAL,
    remarks TEXT
)''')

conn.commit()

# ======================
# UI
# ======================
st.title("Service Management App")

menu = ["Add Customer", "Add Service", "View Records", "Export"]
choice = st.sidebar.selectbox("Menu", menu)

# ======================
# ADD CUSTOMER
# ======================
if choice == "Add Customer":
    st.header("Add Customer")

    name = st.text_input("Customer Name")
    code = st.text_input("Customer Code")
    phone = st.text_input("Phone")
    address = st.text_area("Address")
    model = st.text_input("Model No")

    install_date = st.date_input("Installation Date")

    warranty_from = st.date_input("Warranty From")
    warranty_to = st.date_input("Warranty To")

    contract_from = st.date_input("Contract From")
    contract_to = st.date_input("Contract To")

    if st.button("Save Customer"):
        c.execute("""
            INSERT INTO customers 
            (name, code, phone, address, model, install_date, warranty_from, warranty_to, contract_from, contract_to)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, code, phone, address, model,
             str(install_date), str(warranty_from), str(warranty_to),
             str(contract_from), str(contract_to))
        )
        conn.commit()
        st.success("Customer saved!")

# ======================
# ADD SERVICE ENTRY
# ======================
elif choice == "Add Service":
    st.header("Add Service Record")

    customers = pd.read_sql("SELECT * FROM customers", conn)

    if customers.empty:
        st.warning("No customers available.")
    else:
        customer = st.selectbox("Select Customer", customers["name"])
        cust_id = customers[customers["name"] == customer]["id"].values[0]

        service_date = st.date_input("Date", date.today())
        visit_type = st.selectbox("Visit Type", ["Routine", "Emergency", "Installation"])
        work_details = st.text_area("Work Details")
        parts = st.text_input("Parts Replaced")
        amount = st.number_input("Amount Charged", min_value=0.0)
        remarks = st.text_area("Remarks")

        if st.button("Save Service"):
            c.execute("""
                INSERT INTO service_logs 
                (customer_id, date, visit_type, work_details, parts, amount, remarks)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (cust_id, str(service_date), visit_type, work_details, parts, amount, remarks)
            )
            conn.commit()
            st.success("Service record saved!")

# ======================
# VIEW RECORDS
# ======================
elif choice == "View Records":
    st.header("All Service Records")

    df = pd.read_sql('''
        SELECT customers.name, service_logs.*
        FROM service_logs
        JOIN customers ON customers.id = service_logs.customer_id
    ''', conn)

    st.dataframe(df)

# ======================
# EXPORT
# ======================
elif choice == "Export":
    st.header("Export Data")

    df = pd.read_sql('''
        SELECT customers.name, service_logs.*
        FROM service_logs
        JOIN customers ON customers.id = service_logs.customer_id
    ''', conn)

    # CSV
    if st.button("Export CSV"):
        df.to_csv("service_data.csv", index=False)
        st.success("CSV Exported!")

    # PDF
    if st.button("Export PDF"):
        c_pdf = canvas.Canvas("service_report.pdf", pagesize=letter)
        text = c_pdf.beginText(40, 750)

        for i, row in df.iterrows():
            line = f"{row['name']} | {row['date']} | {row['work_details']} | ₹{row['amount']}"
            text.textLine(line)

        c_pdf.drawText(text)
        c_pdf.save()

        st.success("PDF Exported!")