import streamlit as st
import pandas as pd
import sqlite3
from logic import PoolPlayer, record_match

# 1. Database Setup
DB_FILE = "pool_league.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Create tables if they don't exist
    c.execute('''CREATE TABLE IF NOT EXISTS players 
                 (name TEXT PRIMARY KEY, rating REAL, rd REAL, vol REAL)''')
    # Add some starting players if the table is empty
    c.execute("SELECT COUNT(*) FROM players")
    if c.fetchone()[0] == 0:
        starting_players = [("Player A", 1500, 350, 0.06), ("Player B", 1500, 350, 0.06)]
        c.executemany("INSERT INTO players VALUES (?,?,?,?)", starting_players)
    conn.commit()
    conn.close()

def load_players():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql("SELECT * FROM players", conn)
    conn.close()
    players = {}
    for _, row in df.iterrows():
        players[row['name']] = PoolPlayer(row['name'], row['rating'], row['rd'], row['vol'])
    return players

def save_player(player):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE players SET rating=?, rd=?, vol=? WHERE name=?", 
              (player.mu * 173.7178 + 1500, player.phi * 173.7178, player.sigma, player.name))
    conn.commit()
    conn.close()

# 2. App Interface
st.set_page_config(page_title="K-Pocket Ratings", page_icon="🎱")
init_db()
players = load_players()

st.title("🇰🇷 K-Pocket National Rating System")

tab1, tab2 = st.tabs(["Record Match", "Leaderboard"])

with tab1:
    st.subheader("Enter Match Result")
    with st.form("match_form"):
        winner_name = st.selectbox("Winner", options=list(players.keys()))
        loser_name = st.selectbox("Loser", options=list(players.keys()))
        game_type = st.radio("Game Type", ["8-ball", "9-ball", "10-ball"], horizontal=True)
        submit = st.form_submit_button("Submit Result")
        
        if submit:
            if winner_name == loser_name:
                st.error("Winner and Loser cannot be the same!")
            else:
                winner = players[winner_name]
                loser = players[loser_name]
                record_match(winner, loser, game_type)
                save_player(winner)
                save_player(loser)
                st.success(f"Saved! {winner_name} beat {loser_name}.")

with tab2:
    st.subheader("Current Rankings")
    player_data = [{"Name": p.name, "Rating": p.get_display_rating(), "RD": p.get_display_rd()} for p in players.values()]
    df_display = pd.DataFrame(player_data).sort_values(by="Rating", ascending=False)
    st.table(df_display)
