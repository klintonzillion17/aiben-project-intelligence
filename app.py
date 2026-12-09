
import streamlit as st
import pandas as pd

st.set_page_config(page_title="AIBEN Project Intelligence", page_icon="🏗️", layout="wide")

st.title("🏗️ AIBEN PROJECT INTELLIGENCE")
st.subheader("Project Cost Monitoring & Early-Warning Dashboard")
st.warning("DEMO DATA ONLY: All figures are fictional and are not actual AIBEN financial records.")

if "projects" not in st.session_state:
    st.session_state.projects = pd.DataFrame([
        {"Project": "HUTU", "Budget": 850.0, "Actual": 620.0, "Completion": 58.0},
        {"Project": "Guzape", "Budget": 420.0, "Actual": 260.0, "Completion": 65.0},
        {"Project": "Katampe", "Budget": 380.0, "Actual": 300.0, "Completion": 52.0},
        {"Project": "Wuye", "Budget": 300.0, "Actual": 150.0, "Completion": 60.0},
        {"Project": "Kubwa", "Budget": 250.0, "Actual": 190.0, "Completion": 45.0}
    ])

if "expenses" not in st.session_state:
    st.session_state.expenses = pd.DataFrame([
        {"Project": "HUTU", "Category": "Materials", "Amount": 280.0},
        {"Project": "HUTU", "Category": "Labour", "Amount": 120.0},
        {"Project": "HUTU", "Category": "Equipment", "Amount": 95.0},
        {"Project": "HUTU", "Category": "Contractors", "Amount": 80.0},
        {"Project": "HUTU", "Category": "Other", "Amount": 45.0},
        {"Project": "Guzape", "Category": "Materials", "Amount": 110.0},
        {"Project": "Guzape", "Category": "Labour", "Amount": 55.0},
        {"Project": "Guzape", "Category": "Equipment", "Amount": 35.0},
        {"Project": "Guzape", "Category": "Contractors", "Amount": 40.0},
        {"Project": "Guzape", "Category": "Other", "Amount": 20.0},
        {"Project": "Katampe", "Category": "Materials", "Amount": 135.0},
        {"Project": "Katampe", "Category": "Labour", "Amount": 60.0},
        {"Project": "Katampe", "Category": "Equipment", "Amount": 45.0},
        {"Project": "Katampe", "Category": "Contractors", "Amount": 40.0},
        {"Project": "Katampe", "Category": "Other", "Amount": 20.0},
        {"Project": "Wuye", "Category": "Materials", "Amount": 65.0},
        {"Project": "Wuye", "Category": "Labour", "Amount": 30.0},
        {"Project": "Wuye", "Category": "Equipment", "Amount": 20.0},
        {"Project": "Wuye", "Category": "Contractors", "Amount": 25.0},
        {"Project": "Wuye", "Category": "Other", "Amount": 10.0},
        {"Project": "Kubwa", "Category": "Materials", "Amount": 80.0},
        {"Project": "Kubwa", "Category": "Labour", "Amount": 40.0},
        {"Project": "Kubwa", "Category": "Equipment", "Amount": 30.0},
        {"Project": "Kubwa", "Category": "Contractors", "Amount": 25.0},
        {"Project": "Kubwa", "Category": "Other", "Amount": 15.0}
    ])

def naira(value):
    return f"₦{value:,.2f}M"

projects = st.session_state.projects
total_budget = projects["Budget"].sum()
total_actual = projects["Actual"].sum()

st.header("Portfolio Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Approved Budget", naira(total_budget))
c2.metric("Actual Expenditure", naira(total_actual))
c3.metric("Remaining Budget", naira(total_budget - total_actual))
c4.metric("Budget Used", f"{total_actual / total_budget * 100:.1f}%")

st.progress(min(total_actual / total_budget, 1.0))

st.header("Project Budget vs Actual")
st.bar_chart(projects.set_index("Project")[["Budget", "Actual"]])

st.header("Individual Project Analysis")
selected = st.selectbox("Choose project", projects["Project"].tolist())
project = projects[projects["Project"] == selected].iloc[0]

budget = float(project["Budget"])
actual = float(project["Actual"])
completion = float(project["Completion"])

a, b, c, d = st.columns(4)
a.metric("Approved Budget", naira(budget))
b.metric("Actual Spending", naira(actual))
c.metric("Remaining", naira(budget - actual))
d.metric("Completion", f"{completion:.1f}%")

st.progress(min(completion / 100, 1.0))

st.header("Cost Prediction and Risk")

forecast = actual / (completion / 100) if completion > 0 else 0
variance = forecast - budget

if forecast > budget:
    risk = "HIGH"
elif forecast > budget * 0.90:
    risk = "MEDIUM"
else:
    risk = "LOW"

x, y, z = st.columns(3)
x.metric("Estimated Final Cost", naira(forecast))
y.metric("Projected Variance", naira(variance))
z.metric("Risk Level", risk)

st.info("Forecast uses current expenditure divided by physical completion. It assumes the current spending rate continues. This is a simple run-rate estimate, not a trained machine-learning model.")

st.header("Expense Category Analysis")
expenses = st.session_state.expenses
selected_expenses = expenses[expenses["Project"] == selected]

if not selected_expenses.empty:
    category_summary = selected_expenses.groupby("Category")["Amount"].sum()
    st.bar_chart(category_summary)

st.header("Record New Expense")

with st.form("new_expense"):
    expense_project = st.selectbox("Project", projects["Project"].tolist(), key="expense_project")
    expense_category = st.selectbox("Category", ["Materials", "Labour", "Equipment", "Contractors", "Other"])
    amount = st.number_input("Amount in ₦ millions", min_value=0.1, value=10.0)
    submit = st.form_submit_button("Add Expense")

if submit:
    new_record = pd.DataFrame([{
        "Project": expense_project,
        "Category": expense_category,
        "Amount": amount
    }])
    st.session_state.expenses = pd.concat([expenses, new_record], ignore_index=True)
    index = st.session_state.projects.index[
        st.session_state.projects["Project"] == expense_project
    ][0]
    st.session_state.projects.loc[index, "Actual"] += amount
    st.success("Expense successfully recorded.")
    st.rerun()

st.header("Edit Project Information")
edited = st.data_editor(st.session_state.projects, num_rows="fixed", use_container_width=True)

if st.button("Save Project Changes"):
    if (edited["Budget"] <= 0).any() or (edited["Actual"] < 0).any():
        st.error("Budget must be positive and actual expenditure cannot be negative.")
    elif not edited["Completion"].between(0, 100).all():
        st.error("Completion must be between 0 and 100.")
    else:
        st.session_state.projects = edited.copy()
        st.success("Project information updated.")
        st.rerun()

st.header("Download Reports")

st.download_button(
    "Download Project Report",
    st.session_state.projects.to_csv(index=False),
    "AIBEN_Project_Report.csv",
    "text/csv"
)

st.download_button(
    "Download Expense Report",
    st.session_state.expenses.to_csv(index=False),
    "AIBEN_Expense_Report.csv",
    "text/csv"
)

st.caption("AIBEN Project Intelligence | Academic Demonstration | Fictional Sample Data")


