
import streamlit as st
import pandas as pd


def render_page():
    st.title("⚡ Appliance Insights")

    st.write(
        "Estimate how much electricity your household appliances "
        "may consume based on your usage."
    )

    st.info(
        "These are estimates based on typical appliance power ratings. "
        "Actual consumption varies by model and usage."
    )

    appliances = {
        "Ceiling Fan": 75,
        "LED Bulb": 9,
        "Television": 100,
        "Refrigerator": 200,
        "Air Conditioner": 1500,
        "Washing Machine": 500,
        "Water Heater": 2000,
        "Laptop": 65
    }

    st.subheader("Choose your appliances")

    selected = st.multiselect(
        "Which appliances do you use at home?",
        list(appliances.keys()),
        default=["Ceiling Fan", "LED Bulb", "Television"]
    )

    results = []

    for appliance in selected:
        st.markdown(f"**{appliance}**")

        col1, col2 = st.columns(2)

        with col1:
            quantity = st.number_input(
                f"Number of {appliance}(s)",
                min_value=1,
                max_value=20,
                value=1,
                key=f"qty_{appliance}"
            )

        with col2:
            hours = st.number_input(
                f"Hours used per day — {appliance}",
                min_value=0.0,
                max_value=24.0,
                value=4.0,
                step=0.5,
                key=f"hours_{appliance}"
            )

        daily_units = appliances[appliance] * quantity * hours / 1000
        monthly_units = daily_units * 30

        results.append({
            "Appliance": appliance,
            "Typical power (W)": appliances[appliance],
            "Quantity": quantity,
            "Hours/day": hours,
            "Estimated monthly units": round(monthly_units, 2)
        })

    if results:
        st.divider()
        st.subheader("Your estimated consumption")

        df = pd.DataFrame(results)
        total_units = df["Estimated monthly units"].sum()

        st.metric(
            "Estimated monthly consumption",
            f"{total_units:.2f} units"
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            df.set_index("Appliance")["Estimated monthly units"]
        )

        rate = st.number_input(
            "Electricity rate (₹ per unit)",
            min_value=0.0,
            value=6.0,
            step=0.5,
            key="appliance_electricity_rate"
        )

        st.metric(
            "Estimated monthly appliance cost",
            f"₹{total_units * rate:,.2f}"
        )

        st.caption(
            "The ₹6 default rate is illustrative, not an official tariff. "
            "Use the rate from your electricity bill for a closer estimate. "
            "This is not a measurement of actual appliance consumption."
        )

    else:
        st.warning("Select at least one appliance to see your estimate.")
