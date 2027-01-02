
import streamlit as st

st.set_page_config(
    page_title="EdgeFinder NFL",
    page_icon="🏈",
    layout="centered"
)

st.title("🏈 EdgeFinder NFL")
st.caption("NFL point spread research")

st.divider()

st.subheader("Analyze a matchup")

team = st.text_input("Team")
opponent = st.text_input("Opponent")

st.subheader("Current sportsbook line")

spread = st.number_input(
    "Team's spread",
    min_value=-30.0,
    max_value=30.0,
    value=-3.0,
    step=0.5
)

st.subheader("Your projected spread")

projection = st.number_input(
    "Your estimated spread",
    min_value=-30.0,
    max_value=30.0,
    value=-3.0,
    step=0.5
)

if st.button("Analyze matchup", use_container_width=True):
    if not team or not opponent:
        st.warning("Enter both teams first.")
    else:
        edge = spread - projection

        st.subheader("Initial assessment")

        st.metric("Spread difference", f"{edge:+.1f} points")

        if abs(edge) >= 2.0:
            st.success("Potential value — investigate further.")
        else:
            st.info("No meaningful spread difference. Likely pass.")

        st.caption(
            "This is a preliminary comparison, not a betting recommendation. "
            "A validated projection model and current market data are still needed."
        )

st.divider()
st.caption("EdgeFinder NFL | Foundation build")
