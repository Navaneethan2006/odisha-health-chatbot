import streamlit as st
import emoji
import json
from chatbot.conversation_handler import handle_query

st.set_page_config(page_title="Odisha Health Chatbot", page_icon="🏥", layout="wide")

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'state' not in st.session_state:
    st.state = {'mode': 'greeting', 'symptoms': [], 'q_count': 0, 'chief_complaint': None, 'quiz_q': 0, 'mh_q': 0}
if 'lang' not in st.session_state:
    st.session_state.lang = 'en'

# Title and Sidebar
st.title("🏥 Odisha Health Chatbot")
st.sidebar.header("Health Resources")

# Sidebar: Emergency Contacts
with st.sidebar.expander(emoji.emojize(":phone: Emergency Contacts"), expanded=True):
    st.write("📞 Emergency: 108")
    st.write("📞 Health Helpline: 104")
    st.write("📍 Nearest PHC: Use 'Find Health Camps' below")

# Sidebar: Health Schemes
with st.sidebar.expander(emoji.emojize(":clipboard: Health Schemes"), expanded=False):
    schemes = json.load(open('data/odisha_health_schemes.json'))['schemes']
    for scheme in schemes:
        st.write(f"- {scheme['name']}: {scheme['description']}")

# Sidebar: Vaccination Reminders
with st.sidebar.expander(emoji.emojize(":bell: Vaccination Reminders"), expanded=False):
    age = st.number_input("Your age (or child's age):", min_value=0, max_value=100, value=0)
    if st.button("Get Reminders"):
        reminders = []
        if age < 5:
            reminders.append("Polio booster due at 16-24 months. Check local PHC.")
        elif age < 18:
            reminders.append("Measles-Rubella (MR) vaccine due at 9-12 months.")
        elif age >= 18:
            reminders.append("COVID-19 Booster available at all PHCs.")
        st.write("\n".join(reminders) or "No reminders for this age.")

# Sidebar: Health Quiz
with st.sidebar.expander(emoji.emojize(":game_die: Health Quiz"), expanded=False):
    quizzes = json.load(open('data/quizzes.json'))['quizzes']
    for q in quizzes:
        st.write(q["question"])
        selected = st.radio("Options", q["options"], key=q["question"])
        if st.button("Submit", key=q["question"] + "_submit"):
            if selected.startswith(q["answer"]):
                st.success("Correct! 🎉 Badge earned.")
            else:
                st.error("Incorrect. Try again!")

# Sidebar: Health Camps
with st.sidebar.expander(emoji.emojize(":world_map: Find Health Camps"), expanded=False):
    location = st.text_input("Your location (e.g., Cuttack):")
    if st.button("Search Camps"):
        camps = [c for c in json.load(open('data/vaccination_schedule.json'))['health_camps'] if location.lower() in c['location'].lower()]
        st.write("\n".join([f"{c['date']}: {c['location']} - {c['focus']}" for c in camps]) or "No camps found for this location.")

# Sidebar: Mental Health Screening
with st.sidebar.expander(emoji.emojize(":brain: Mental Health Screening"), expanded=False):
    mh_data = json.load(open('data/mental_health.json'))['questions']
    for q in mh_data:
        st.write(q["question"])
        selected = st.radio("Answer", ["Yes", "No"], key=q["question"])
        if st.button("Submit", key=q["question"] + "_submit"):
            if selected == q["answer"]:
                st.warning(q["tip"])
            else:
                st.success("Good to hear! Stay healthy.")

# Language Toggle
st.session_state.lang = st.sidebar.selectbox("Language", ["English", "Odia"], index=0 if st.session_state.lang == 'en' else 1)
lang = 'or' if st.session_state.lang == 'Odia' else 'en'

# Chat Interface
st.subheader("Chat with the Health Bot")
with st.form(key='chat_form', clear_on_submit=True):
    user_input = st.text_input("Your message:", key="user_input")
    submit = st.form_submit_button("Send")
    if submit and user_input:
        response, st.state = handle_query(user_input, lang=lang, state=st.state)
        st.session_state.chat_history.append({"user": user_input, "bot": response})

# Display Chat History
for chat in st.session_state.chat_history:
    st.write(f"👤 {chat['user']}")
    st.write(f"🤖 {chat['bot']}")