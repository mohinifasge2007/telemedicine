import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Telemedicine Growth Simulator", layout="wide")

st.title("📊 Telemedicine App – Growth & Capacity Simulator")

# Sidebar Inputs
st.sidebar.header("⚙️ Simulation Controls")

DAYS = st.sidebar.slider("Days", 100, 365, 365)
MAX_CAPACITY = st.sidebar.number_input("Max Capacity (appointments/day)", 100, 1000, 500)
BASE_USERS = st.sidebar.number_input("Initial Users", 50, 1000, 200)

growth_rate = st.sidebar.slider("Growth Rate (% per day)", 0.1, 1.0, 0.4) / 100
marketing_boost = st.sidebar.slider("Marketing Boost (%)", 5, 50, 15) / 100
churn_rate = st.sidebar.slider("Churn Rate (% per day)", 0.0, 1.0, 0.2) / 100
appt_per_user = st.sidebar.slider("Appointments per User", 0.1, 1.0, 0.6)

MARKETING_DAYS = [60, 150, 240, 310]
PEAK_SEASONS = [30, 180, 270, 355]


# Simulation Function
def simulate(growth_rate, marketing_boost, churn_rate):
    users, appointments, load = [], [], []
    active = BASE_USERS

    for day in range(DAYS):
        boost = marketing_boost if day in MARKETING_DAYS else 0
        seasonal = 1.25 if day in PEAK_SEASONS else 1.0

        active = active * (1 + growth_rate + boost - churn_rate)
        active = min(active, MAX_CAPACITY / appt_per_user)

        appt = min(active * appt_per_user * seasonal, MAX_CAPACITY)

        users.append(active)
        appointments.append(appt)
        load.append((appt / MAX_CAPACITY) * 100)

    return np.array(users), np.array(appointments), np.array(load)


# Run Simulation
u1, a1, l1 = simulate(growth_rate, marketing_boost, churn_rate)

# Charts
st.subheader("📈 Simulation Results")

col1, col2 = st.columns(2)

with col1:
    fig, ax = plt.subplots()
    ax.plot(u1, label="Active Users")
    ax.set_title("Active Users Over Time")
    ax.legend()
    st.pyplot(fig)

with col2:
    fig, ax = plt.subplots()
    ax.plot(a1, label="Daily Appointments")
    ax.axhline(MAX_CAPACITY, linestyle='--')
    ax.set_title("Appointments vs Capacity")
    ax.legend()
    st.pyplot(fig)

# Load Chart
fig, ax = plt.subplots()
ax.plot(l1, label="Load %")
ax.axhline(80, linestyle='--', label="Risk Threshold")
ax.set_title("System Load (%)")
ax.legend()

st.pyplot(fig)

# Metrics
st.subheader("📊 Key Metrics")

col3, col4, col5 = st.columns(3)

col3.metric("Final Users", int(u1[-1]))
col4.metric("Peak Load %", f"{max(l1):.1f}%")
col5.metric("Days > 80% Load", int(np.sum(l1 > 80)))

# Insight
st.subheader("🧠 Insights")

if max(l1) >= 100:
    st.error("⚠️ System hits full capacity. Scaling required!")
elif max(l1) > 80:
    st.warning("⚠️ High load detected. Monitor closely.")
else:
    st.success("✅ System operating within safe limits.")