import streamlit as st
import pandas as pd
from logic import PoolPlayer, record_match

st.set_page_config(page_title="K-Pocket Ratings", page_icon="🎱")

st.title("🇰🇷 K-Pocket National Rating System")
st.markdown("Custom Glicko-2 rankings for 8, 9, and 10-ball.")

# Temporary player storage (For a permanent league, you'll eventually need a database)
if 'players' not in st.session_state:
    st.session_state.players = {
        "Player A": PoolPlayer("Player A"),
        "Player B": PoolPlayer("Player B"),
        "Player C": PoolPlayer("Player C")
    }

tab1, tab2 = st.tabs(["Record Match", "Leaderboard"])

with tab1:
    st.subheader("Enter Match Result")
    with st.form("match_form"):
        winner_name = st.selectbox("Winner", options=list(st.session_state.players.keys()))
        loser_name = st.selectbox("Loser", options=list(st.session_state.players.keys()))
        game_type = st.radio("Game Type", ["8-ball", "9-ball", "10-ball"], horizontal=True)
        submit = st.form_submit_button("Submit Result")
        
        if submit:
            if winner_name == loser_name:
                st.error("Winner and Loser cannot be the same person!")
            else:
                record_match(st.session_state.players[winner_name], st.session_state.players[loser_name], game_type)
                st.success(f"Match recorded! {winner_name} defeated {loser_name} in {game_type}.")

with tab2:
    st.subheader("Current Rankings")
    player_data = []
    for p in st.session_state.players.values():
        player_data.append({
            "Name": p.name,
            "Rating": p.get_display_rating(),
            "RD (Uncertainty)": p.get_display_rd()
        })
    
    df = pd.DataFrame(player_data).sort_values(by="Rating", ascending=False)
    st.table(df)
