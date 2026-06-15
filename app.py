import streamlit as st
from streamlit_option_menu import option_menu
import sqlite3
import pandas as pd
import streamlit.components.v1 as components
import os

# --- 0. Database Initialization (IMPROVEMENT: Auto-create tables if they don't exist) ---
def init_db():
    conn = sqlite3.connect("bet_tracker.db")
    cursor = conn.cursor()
    
    # Create Wallet Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wallet (
            id INTEGER PRIMARY KEY, budget REAL, winnings REAL
        )
    """)
    # Insert default wallet row if empty
    cursor.execute("SELECT COUNT(*) FROM wallet")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO wallet (budget, winnings) VALUES (0.0, 0.0)")

    # Create NBA, WNBA, MLB Tables
    for table in ["nba_bets", "wnba_bets", "mlb_bets"]:
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player TEXT, team TEXT, bet_type TEXT, 
                line REAL, odds REAL, stake REAL, 
                notes TEXT, status TEXT DEFAULT 'Pending'
            )
        """)
        
    # Create Parlay Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parlay_bets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sport TEXT, num_legs INTEGER, details TEXT, 
            total_odds REAL, stake REAL, status TEXT DEFAULT 'Pending'
        )
    """)
    
    conn.commit()
    conn.close()

# Run DB initialization on startup
init_db()

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="My Betting Tracker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. Sidebar Navigation ---
with st.sidebar:
    st.markdown("## 📊 Betting Analytics")
    
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "NBA", "WNBA", "MLB", "Bucket to Bucks", "Parlays", "Wallet", "Analytics"],
        icons=["house", "basketball", "dribbble", "browser-edge", "bucket", "ticket", "wallet2", "bar-chart-line"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "orange", "font-size": "18px"}, 
            "nav-link": {"font-size": "16px", "text-align": "left", "margin":"0px", "--hover-color": "#333"},
            "nav-link-selected": {"background-color": "#4CAF50"},
        }
    )

# --- 3. Page Routing ---

if selected == "Dashboard":
    st.title("🏠 Dashboard")
    st.write("Welcome to your Personal Betting Tracker!")
    st.info("This space will display the summary of your Budget, Winnings, and Net Units.")

elif selected == "NBA":
    st.title("🏀 NBA Tracker")
    
    # Embedded Website
    st.subheader("📈 NBA Stats Database")
    components.iframe("https://www.basketball-reference.com/", height=500, scrolling=True)
    
    st.divider()
    st.write("Enter player details and place your bet. The stake will be deducted from your Wallet.")

    col1, col2 = st.columns(2)
    
    with col1:
        # Replaced dropdown with forced uppercase text input
        selected_team = st.text_input("Enter Team Name (e.g., LAKERS)").upper()
        selected_player = st.text_input("Enter Player Name (e.g., LEBRON JAMES)").upper()
        bet_type = st.selectbox("Bet Type", ["Points", "Rebounds"])
    
    with col2:
        if bet_type == "Points":
            lines = [f"Over {x}.5" for x in range(7, 40)]
        else:
            lines = [f"Over {x}.5" for x in range(2, 20)]
            
        selected_line = st.selectbox("Line", lines)
        odds = st.number_input("Odds (e.g., -110, +150)", value=-110, step=10)
        stake = st.number_input("Stake ($)", min_value=0.0, step=10.0)
    
    notes = st.text_input("Notes (Why are you placing this bet?)")

    if st.button("Submit NBA Bet", use_container_width=True):
        if not selected_player or not selected_team:
            st.error("Please enter both Team and Player names.")
        else:
            conn = sqlite3.connect("bet_tracker.db")
            cursor = conn.cursor()
            
            line_number = float(selected_line.replace("Over ", ""))

            cursor.execute("""
                INSERT INTO nba_bets (player, team, bet_type, line, odds, stake, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (selected_player, selected_team, bet_type, line_number, odds, stake, notes))
            
            cursor.execute("UPDATE wallet SET budget = budget - ? WHERE id = 1", (stake,))
            
            conn.commit()
            conn.close()
            
            st.success(f"✅ Bet Successfully Saved for {selected_player}! Your wallet has been updated.")

elif selected == "WNBA":
    st.title("🏀 WNBA Tracker")
    
    # Embedded Website
    st.subheader("📈 WNBA Stats Database")
    components.iframe("https://www.basketball-reference.com/wnba/", height=500, scrolling=True)
    
    st.divider()
    st.write("Enter player details and place your bet. The stake will be deducted from your Wallet.")

    col1, col2 = st.columns(2)
    
    with col1:
        selected_team = st.text_input("Enter Team Name (WNBA)").upper()
        selected_player = st.text_input("Enter Player Name (WNBA)").upper()
        bet_type = st.selectbox("Bet Type", ["Points", "Rebounds", "Assists", "Threes Made"], key="wnba_bet_type")
    
    with col2:
        if bet_type in ["Points", "Rebounds", "Assists"]:
            lines = [f"Over {x}.5" for x in range(2, 35)]
        else:
            lines = [f"Over {x}.5" for x in range(0, 10)]
            
        selected_line = st.selectbox("Line", lines, key="wnba_line")
        odds = st.number_input("Odds (e.g., -110, +150)", value=-110, step=10, key="wnba_odds")
        stake = st.number_input("Stake ($)", min_value=0.0, step=10.0, key="wnba_stake")
    
    notes = st.text_input("Notes (Why are you placing this bet?)", key="wnba_notes")

    if st.button("Submit WNBA Bet", use_container_width=True):
        if not selected_player or not selected_team:
            st.error("Please enter both Team and Player names.")
        else:
            conn = sqlite3.connect("bet_tracker.db")
            cursor = conn.cursor()
            
            line_number = float(selected_line.replace("Over ", ""))

            cursor.execute("""
                INSERT INTO wnba_bets (player, team, bet_type, line, odds, stake, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (selected_player, selected_team, bet_type, line_number, odds, stake, notes))
            
            cursor.execute("UPDATE wallet SET budget = budget - ? WHERE id = 1", (stake,))
            
            conn.commit()
            conn.close()
            
            st.success(f"✅ Bet Successfully Saved for {selected_player}! Your wallet has been updated.")

elif selected == "MLB":
    st.title("⚾ MLB Tracker")
    
    # Embedded Website
    st.subheader("📈 MLB Stats Database")
    components.iframe("https://www.baseball-reference.com/", height=500, scrolling=True)
    
    st.divider()
    st.write("Enter player details and place your bet. The stake will be deducted from your Wallet.")

    col1, col2 = st.columns(2)
    
    with col1:
        selected_team = st.text_input("Enter Team Name (MLB)").upper()
        selected_player = st.text_input("Enter Player Name (MLB)").upper()
        bet_type = st.selectbox("Bet Type", ["Hits", "Home Runs", "Strikeouts (Pitcher)"], key="mlb_bet_type")
    
    with col2:
        if bet_type == "Strikeouts (Pitcher)":
            lines = [f"Over {x}.5" for x in range(2, 12)]
        else:
            lines = [f"Over 0.5", "Over 1.5", "Over 2.5", "Over 3.5"]
            
        selected_line = st.selectbox("Line", lines, key="mlb_line")
        odds = st.number_input("Odds (e.g., -110, +150)", value=-110, step=10, key="mlb_odds")
        stake = st.number_input("Stake ($)", min_value=0.0, step=10.0, key="mlb_stake")
    
    notes = st.text_input("Notes (Why are you placing this bet?)", key="mlb_notes")

    if st.button("Submit MLB Bet", use_container_width=True):
        if not selected_player or not selected_team:
            st.error("Please enter both Team and Player names.")
        else:
            conn = sqlite3.connect("bet_tracker.db")
            cursor = conn.cursor()
            
            line_number = float(selected_line.replace("Over ", ""))

            cursor.execute("""
                INSERT INTO mlb_bets (player, team, bet_type, line, odds, stake, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (selected_player, selected_team, bet_type, line_number, odds, stake, notes))
            
            cursor.execute("UPDATE wallet SET budget = budget - ? WHERE id = 1", (stake,))
            
            conn.commit()
            conn.close()
            
            st.success(f"✅ Bet Successfully Saved for {selected_player}! Your wallet has been updated.")

elif selected == "Bucket to Bucks":
    st.title("🪣 Bucket to Bucks")
    st.write("Direct access to the Bucket to Bucks platform.")
    target_url = "https://bucketstobucks.com/" 
    components.iframe(target_url, height=800, scrolling=True)

elif selected == "Parlays":
    st.title("🎫 Parlay Builder")
    st.write("Build 3-leg to 6-leg parlays for detailed tracking.")

    sport_choice = st.selectbox("Select Sport for Parlay", ["NBA", "WNBA", "MLB"])
    num_legs = st.selectbox("How many legs?", [3, 4, 5, 6])

    with st.form("parlay_form"):
        st.write(f"### 🎟️ {num_legs}-Leg {sport_choice} Ticket")
        
        parlay_details = ""
        for i in range(num_legs):
            st.markdown(f"**Leg {i+1}**")
            col1, col2 = st.columns(2)
            with col1:
                # Forced uppercase here too
                player = st.text_input(f"Player / Team (Leg {i+1})", key=f"parlay_player_{i}").upper()
            with col2:
                bet = st.text_input(f"Bet & Line (Leg {i+1})", key=f"parlay_bet_{i}")
            
            if player and bet:
                parlay_details += f"[Leg {i+1}: {player} - {bet}] "

        st.divider()
        total_odds = st.number_input("Total Parlay Odds (e.g., +450, +1200)", step=50)
        stake = st.number_input("Stake ($)", min_value=0.0, step=10.0)

        submitted = st.form_submit_button("Submit Parlay Ticket", use_container_width=True)
        
        if submitted:
            conn = sqlite3.connect("bet_tracker.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO parlay_bets (sport, num_legs, details, total_odds, stake, status)
                VALUES (?, ?, ?, ?, ?, 'Pending')
            """, (sport_choice, num_legs, parlay_details, total_odds, stake))
            
            cursor.execute("UPDATE wallet SET budget = budget - ? WHERE id = 1", (stake,))
            
            conn.commit()
            conn.close()
            
            st.success("✅ Parlay Ticket Successfully Saved! Your wallet has been updated.")

elif selected == "Wallet":
    st.title("💰 Wallet Management")
    st.write("Manage and track your bankroll here.")

    conn = sqlite3.connect("bet_tracker.db")
    cursor = conn.cursor()
    cursor.execute("SELECT budget, winnings FROM wallet WHERE id=1")
    wallet_data = cursor.fetchone()
    
    budget = wallet_data[0] if wallet_data else 0.0
    winnings = wallet_data[1] if wallet_data else 0.0

    col1, col2, col3 = st.columns(3)
    col1.metric("Current Budget (Bankroll)", f"${budget:,.2f}")
    col2.metric("Total Winnings", f"${winnings:,.2f}")
    col3.metric("Net Units", "0.0") 

    st.divider()

    st.subheader("💳 Deposit Funds")
    col_dep, _ = st.columns(2) 
    with col_dep:
        deposit_amount = st.number_input("Amount to add to Budget:", min_value=0.0, step=50.0)
        if st.button("Add Funds", type="primary"):
            if deposit_amount > 0:
                cursor.execute("UPDATE wallet SET budget = budget + ? WHERE id=1", (deposit_amount,))
                conn.commit()
                st.success(f"Successfully added ${deposit_amount:,.2f} to your bankroll!")
                st.rerun() 
            else:
                st.warning("Please enter an amount greater than 0.")
    
    conn.close()

elif selected == "Analytics":
    st.title("📊 Analytics & Data Tracking")
    st.write("View your separated bins and betting history to analyze patterns.")

    conn = sqlite3.connect("bet_tracker.db")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏀 NBA", "🏀 WNBA", "⚾ MLB", "🎫 Parlays", "📈 Charts"])

    with tab1:
        st.subheader("NBA Betting Bin")
        df_nba = pd.read_sql_query("SELECT * FROM nba_bets", conn)
        if not df_nba.empty:
            st.dataframe(df_nba, use_container_width=True)
        else:
            st.info("No NBA bets found.")

    with tab2:
        st.subheader("WNBA Betting Bin")
        df_wnba = pd.read_sql_query("SELECT * FROM wnba_bets", conn)
        if not df_wnba.empty:
            st.dataframe(df_wnba, use_container_width=True)
        else:
            st.info("No WNBA bets found.")

    with tab3:
        st.subheader("MLB Betting Bin")
        df_mlb = pd.read_sql_query("SELECT * FROM mlb_bets", conn)
        if not df_mlb.empty:
            st.dataframe(df_mlb, use_container_width=True)
        else:
            st.info("No MLB bets found.")

    with tab4:
        st.subheader("Parlay Tickets Bin")
        df_parlays = pd.read_sql_query("SELECT * FROM parlay_bets", conn)
        if not df_parlays.empty:
            st.dataframe(df_parlays, use_container_width=True)
        else:
            st.info("No Parlays found.")

    with tab5:
        st.subheader("Total Stake Overview")
        st.write("View your Total Risked Amount across all sports.")
        
        nba_stake = df_nba['stake'].sum() if not df_nba.empty else 0
        wnba_stake = df_wnba['stake'].sum() if not df_wnba.empty else 0
        mlb_stake = df_mlb['stake'].sum() if not df_mlb.empty else 0
        parlay_stake = df_parlays['stake'].sum() if not df_parlays.empty else 0

        if sum([nba_stake, wnba_stake, mlb_stake, parlay_stake]) > 0:
            chart_data = pd.DataFrame({
                "Sport": ["NBA", "WNBA", "MLB", "Parlays"],
                "Total Staked ($)": [nba_stake, wnba_stake, mlb_stake, parlay_stake]
            }).set_index("Sport")
            st.bar_chart(chart_data)
        else:
            st.warning("Please submit a bet to view chart data.")

    conn.close()