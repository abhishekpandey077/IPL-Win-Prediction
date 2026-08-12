import streamlit as st
import pandas as pd
import pickle

# Load trained model
with open("ipl_model.pkl", "rb") as file:
    pipe = pickle.load(file)

# IPL Teams
teams = [
    'Sunrisers Hyderabad',
    'Mumbai Indians',
    'Royal Challengers Bangalore',
    'Kolkata Knight Riders',
    'Kings XI Punjab',
    'Chennai Super Kings',
    'Rajasthan Royals',
    'Delhi Capitals'
]

# Page configuration
st.set_page_config(
    page_title="IPL Win Predictor",
    page_icon="🏏"
)

# Title
st.title("🏏 IPL Win Predictor")
st.write("Predict the winning probability during an IPL chase.")

# Team selection
batting_team = st.selectbox("Batting Team", teams)
bowling_team = st.selectbox("Bowling Team", teams)

# City
city = st.text_input("City")

# Target
target = st.number_input("Target Runs", min_value=1, max_value=300, value=180)

# Current score
current_score = st.number_input("Current Score", min_value=0, max_value=300, value=100)

# Overs
overs_completed = st.number_input("Overs Completed", min_value=0, max_value=19, value=10, step=1)
balls_completed = st.number_input("Balls in Current Over", min_value=0, max_value=5, value=0, step=1)

# Wickets
wickets_lost = st.number_input("Wickets Lost", min_value=0, max_value=10, value=2)

# Prediction button
if st.button("Predict Winner"):

    if batting_team == bowling_team:
        st.error("Batting and Bowling teams cannot be the same.")

    elif current_score > target:
        st.error("Current score cannot be greater than target.")

    else:
        # Runs remaining
        runs_left = target - current_score

        # Balls bowled / balls remaining
        balls_bowled = (overs_completed * 6) + balls_completed
        balls_left = 120 - balls_bowled
        if balls_left <= 0:
            balls_left = 1

        # Wickets remaining
        wickets = 10 - wickets_lost

        # Current Run Rate
        if balls_bowled > 0:
            crr = (current_score * 6) / balls_bowled
        else:
            crr = 0

        # Required Run Rate
        rrr = (runs_left * 6) / balls_left

        # Create input dataframe
        input_df = pd.DataFrame({
            'batting_team': [batting_team],
            'bowling_team': [bowling_team],
            'city': [city],
            'runs_left': [runs_left],
            'balls_left': [balls_left],
            'wickets': [wickets],
            'total_runs_x': [target],
            'crr': [crr],
            'rrr': [rrr]
        })

        # Model prediction
        probability = pipe.predict_proba(input_df)[0]

        # Probabilities
        lose_probability = probability[0] * 100
        win_probability = probability[1] * 100

        # Winner
        if win_probability >= lose_probability:
            predicted_winner = batting_team
        else:
            predicted_winner = bowling_team

        # Results
        st.subheader("🏆 Prediction")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(batting_team, f"{win_probability:.2f}%")

        with col2:
            st.metric(bowling_team, f"{lose_probability:.2f}%")

        st.success(f"Predicted Winner: {predicted_winner}")

        # Match situation
        st.subheader("📊 Match Situation")

        st.write(f"**Runs Left:** {runs_left}")
        st.write(f"**Balls Left:** {balls_left}")
        st.write(f"**Wickets Remaining:** {wickets}")
        st.write(f"**Current Run Rate:** {crr:.2f}")
        st.write(f"**Required Run Rate:** {rrr:.2f}")

