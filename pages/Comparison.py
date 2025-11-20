import streamlit as st

st.title("Capacity Comparison")

st.markdown("This page compares two booking scenarios with identical inputs but calculated separately.")

# Layout: Two columns side by side
col1, col2 = st.columns(2)

# ---------------- LEFT SIDE ----------------
with col1:
    st.subheader("Old Period: ")

    travel_date_a = st.date_input("Travel Date:")
    days_to_travel_a = st.number_input("Days to Travel:", min_value=0, value=0)
    bookings_in_a = st.number_input("Bookings Already In:", min_value=0, value=0)
    bookings_future_a = st.number_input("Bookings in Future:", min_value=0, value=0)
    total_bookings_a = st.number_input("Total Bookings:", min_value=0, value=0)
    cancelled_bookings_a = st.number_input("Cancelled Bookings:", min_value=0, value=0)
    cancelled_per_a = st.number_input("Cancellation %:", min_value=0, value=0)

    total_a = bookings_in_a + bookings_future_a
    pct_a = (bookings_in_a / total_a) if total_a > 0 else 0
    xxln_a = (bookings_future_a / total_a) if total_a > 0 else 0

    with st.expander("Expand Scenario A Details"):
        st.write(f"**Total Bookings:** {total_a}")
        st.write(f"**Percentage of Bookings:** {pct_a:.2%}")
        st.write(f"**XXLN:** {xxln_a:.2%}")


# ---------------- RIGHT SIDE ----------------
with col2:
    st.subheader("Current Period: ")

    travel_date_b = st.date_input("Travel Date: ")
    days_to_travel_b = st.number_input("Days to Travel: ", min_value=0, value=0)
    bookings_in_b = st.number_input("Bookings Already In: ", min_value=0, value=0)
    bookings_future_b = st.number_input("Bookings in Future: ", min_value=0, value=0)
    total_bookings_b = st.number_input("Total Bookings: ", min_value=0, value=0)
    cancelled_bookings_b = st.number_input("Already Cancelled: ", min_value=0, value=0)
    cancelled_per_b = st.number_input("Expected Cancellation %: ", min_value=0, value=0)

    total_b = bookings_in_b + bookings_future_b
    pct_b = (bookings_in_b / total_b) if total_b > 0 else 0
    xxln_b = (bookings_future_b / total_b) if total_b > 0 else 0

    with st.expander("Expand Scenario B Details"):
        st.write(f"**Total Bookings:** {total_b}")
        st.write(f"**Percentage of Bookings:** {pct_b:.2%}")
        st.write(f"**XXLN:** {xxln_b:.2%}")
