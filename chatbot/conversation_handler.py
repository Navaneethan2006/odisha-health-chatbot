from models.biobert_model import extract_symptoms
from models.disease_predictor import predict_disease
from utils.translator import detect_language, translate_text
import json
from config.config import DECISION_TREE, MOCK_GOV_API

def load_json(file_path):
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except:
        return {}

schemes_data = load_json('data/odisha_health_schemes.json')
vaccinations_data = load_json('data/vaccination_schedule.json')

def mock_gov_api_fetch(endpoint):
    if endpoint == "/schemes":
        return schemes_data
    elif endpoint == "/vaccinations":
        return vaccinations_data
    return {}

def get_templated_response(key, extra=None):
    templates = {
        "greeting": "Hello! How can I help you today? Describe symptoms or ask about health schemes/vaccinations.",
        "symptom_init": "Tell me about your symptoms.",
        "question": f"To better understand, {extra} Please reply." if extra else "",
        "low_info": "Based on limited info, see a doctor for a proper diagnosis.",
        "general": "To stay healthy, maintain a balanced diet, exercise regularly, stay hydrated, and follow vaccination schedules.",
        "no_input": "Please provide more details or ask a question."
    }
    return templates.get(key, "Sorry, I didn't understand. Please rephrase.")

def handle_query(user_input, lang='en', state=None):
    # Robust state init
    state = state or {}
    state.setdefault('mode', 'greeting')
    state.setdefault('symptoms', [])
    state.setdefault('q_count', 0)
    state.setdefault('chief_complaint', None)
    state.setdefault('quiz_q', 0)
    state.setdefault('mh_q', 0)
    
    if not user_input.strip():
        return get_templated_response('no_input'), state
    
    detected_lang = detect_language(user_input)
    orig_input = user_input
    if detected_lang != 'en':
        user_input = translate_text(user_input, 'en')
        if user_input == orig_input:
            print(f"DEBUG - Translation failed for input: {orig_input}")
            return "Sorry, translation issue. Please try in English or rephrase in Odia.", state
    
    symptoms = extract_symptoms(user_input)
    
    # Debug state
    print(f"DEBUG - Input: {user_input} | Symptoms: {state['symptoms']} | New Symptoms: {symptoms} | Mode: {state['mode']} | Q_count: {state['q_count']}")
    
    response = ""
    # Stop phrases to trigger prediction
    stop_phrases = ["thats all", "thats it", "no more", "all done", "nothing else", "stop", "no other symptoms", "ସବୁ ସରିଗଲା", "ଆଉ ନାହିଁ"]
    
    # Priority 1: Specific intents
    if "scheme" in user_input.lower():
        data = mock_gov_api_fetch("/schemes")
        response = "Odisha Health Schemes:\n" + "\n".join([f"- {s['name']}: {s['description']}" for s in data.get('schemes', [])])
        state['mode'] = 'general'
    
    elif "vaccination" in user_input.lower() or "camp" in user_input.lower():
        data = mock_gov_api_fetch("/vaccinations")
        response = "Vaccinations:\n" + "\n".join([f"- {v['vaccine']}: {v['schedule']}" for v in data.get('vaccinations', [])])
        response += "\nHealth Camps:\n" + "\n".join([f"- {c['date']}: {c['location']} - {c['focus']}" for c in data.get('health_camps', [])])
        state['mode'] = 'general'
    
    elif "health" in user_input.lower() or "healthy" in user_input.lower():
        response = get_templated_response('general')
        state['mode'] = 'general'
    
    # Priority 2: Vaccination reminders intent
    elif "reminder" in user_input.lower() or "schedule" in user_input.lower():
        response = "Personalized Reminders:\n"
        if "child" in user_input.lower():
            response += "For children under 5: Polio at birth, 6 weeks, etc. Next camp: Oct 1, 2025."
        else:
            response += "For adults: COVID-19 Booster for 18+. Eligibility: Prior doses."
        state['mode'] = 'general'
    
    # Priority 3: Quiz intent
    elif "quiz" in user_input.lower() or "game" in user_input.lower():
        quizzes = json.load(open('data/quizzes.json'))['quizzes']
        if state['quiz_q'] < len(quizzes):
            q = quizzes[state['quiz_q']]
            response = f"Health Quiz: {q['question']}\n" + "\n".join(q['options']) + "\nReply with A, B, or C."
            state['mode'] = 'quiz'
        else:
            response = "Quiz completed! Try again with 'quiz'."
            state['mode'] = 'general'
            state['quiz_q'] = 0
    
    # Priority 4: Mental health intent
    elif "mental" in user_input.lower() or "stress" in user_input.lower():
        mh_data = json.load(open('data/mental_health.json'))['questions']
        if state['mh_q'] < len(mh_data):
            q = mh_data[state['mh_q']]
            response = f"Mental Health Screening: {q['question']}\nReply with Yes or No."
            state['mode'] = 'mental_health'
        else:
            response = "Screening completed. Call 104 for support or try again with 'mental health'."
            state['mode'] = 'general'
            state['mh_q'] = 0
    
    # Priority 5: Stop phrases
    elif any(phrase in user_input.lower() for phrase in stop_phrases):
        if state['symptoms']:
            disease, confidence, advice, emergency = predict_disease(state['symptoms'], state['chief_complaint'], raw_input=user_input)
            if disease is None:
                response = get_templated_response('low_info')
            else:
                response = f"Likely: {disease} (Confidence: {confidence}%).\n{advice}"
            state['mode'] = 'general'
            state['symptoms'] = []
            state['q_count'] = 0
            state['chief_complaint'] = None
        else:
            response = "No symptoms provided. Please describe your symptoms or ask about health schemes."
            state['mode'] = 'general'
    
    # Priority 6: Symptom flow
    elif symptoms or any(s in user_input.lower() for s in ["symptom", "sick", "pain", "fever", "high fever"]):
        state['symptoms'].extend([s for s in symptoms if s not in state['symptoms']])
        if state['chief_complaint'] is None:
            state['chief_complaint'] = next((s for s in symptoms if s in DECISION_TREE), "default")
        state['mode'] = 'questioning'
        # Check red-flags
        disease, confidence, advice, emergency = predict_disease(state['symptoms'], state['chief_complaint'], raw_input=user_input)
        if emergency:
            response = advice
            state['mode'] = 'general'
            state['symptoms'] = []
            state['q_count'] = 0
            state['chief_complaint'] = None
        else:
            tree = DECISION_TREE.get(state['chief_complaint'], DECISION_TREE["default"])
            if state['q_count'] < min(3, len(tree['questions'])) and len(state['symptoms']) < 3:
                next_q = tree['questions'][state['q_count']]
                response = get_templated_response('question', next_q)
                state['q_count'] += 1
            else:
                disease, confidence, advice, emergency = predict_disease(state['symptoms'], state['chief_complaint'], raw_input=user_input)
                if disease is None:
                    response = get_templated_response('low_info')
                else:
                    response = f"Likely: {disease} (Confidence: {confidence}%).\n{advice}"
                state['mode'] = 'general'
                state['symptoms'] = []
                state['q_count'] = 0
                state['chief_complaint'] = None
    
    # Priority 7: Questioning continuation
    elif state['mode'] == 'questioning':
        if symptoms:
            state['symptoms'].extend([s for s in symptoms if s not in state['symptoms']])
        else:
            state['symptoms'].append(user_input.lower())  # Add context (e.g., "severe")
        state['q_count'] += 1
        # Check red-flags
        disease, confidence, advice, emergency = predict_disease(state['symptoms'], state['chief_complaint'], raw_input=user_input)
        if emergency:
            response = advice
            state['mode'] = 'general'
            state['symptoms'] = []
            state['q_count'] = 0
            state['chief_complaint'] = None
        else:
            tree = DECISION_TREE.get(state['chief_complaint'], DECISION_TREE["default"])
            if state['q_count'] < min(3, len(tree['questions'])) and len(state['symptoms']) < 3:
                next_q = tree['questions'][state['q_count']]
                response = get_templated_response('question', next_q)
            else:
                disease, confidence, advice, emergency = predict_disease(state['symptoms'], state['chief_complaint'], raw_input=user_input)
                if disease is None:
                    response = get_templated_response('low_info')
                else:
                    response = f"Likely: {disease} (Confidence: {confidence}%).\n{advice}"
                state['mode'] = 'general'
                state['symptoms'] = []
                state['q_count'] = 0
                state['chief_complaint'] = None
    
    # Priority 8: Quiz continuation
    elif state['mode'] == 'quiz':
        quizzes = json.load(open('data/quizzes.json'))['quizzes']
        if state['quiz_q'] < len(quizzes):
            q = quizzes[state['quiz_q']]
            if user_input.upper() in ['A', 'B', 'C']:
                if user_input.upper() == q['answer']:
                    response = "Correct! 🎉 Next question: "
                else:
                    response = "Incorrect. Try again or type 'next' for the next question."
                state['quiz_q'] += 1
                if state['quiz_q'] < len(quizzes):
                    response += f"{quizzes[state['quiz_q']]['question']}\n" + "\n".join(quizzes[state['quiz_q']]['options']) + "\nReply with A, B, or C."
                else:
                    response += "Quiz completed! Try again with 'quiz'."
                    state['mode'] = 'general'
                    state['quiz_q'] = 0
            else:
                response = "Please reply with A, B, or C."
    
    # Priority 9: Mental health continuation
    elif state['mode'] == 'mental_health':
        mh_data = json.load(open('data/mental_health.json'))['questions']
        if state['mh_q'] < len(mh_data):
            q = mh_data[state['mh_q']]
            if user_input.lower() in ['yes', 'no']:
                if user_input.lower() == q['answer'].lower():
                    response = q['tip']
                else:
                    response = "Good to hear! Next question: "
                state['mh_q'] += 1
                if state['mh_q'] < len(mh_data):
                    response += f"{mh_data[state['mh_q']]['question']}\nReply with Yes or No."
                else:
                    response += "Screening completed. Call 104 for support or try again with 'mental health'."
                    state['mode'] = 'general'
                    state['mh_q'] = 0
            else:
                response = "Please reply with Yes or No."
    
    # Priority 10: Greeting/reset
    elif "hi" in user_input.lower() or "hello" in user_input.lower() or "ନମସ୍କାର" in user_input.lower():
        response = get_templated_response('greeting')
        state['mode'] = 'symptom_init'
        state['symptoms'] = []
        state['q_count'] = 0
        state['chief_complaint'] = None
    
    # Fallback
    else:
        response = get_templated_response('general')
        state['mode'] = 'general'
    
    if lang == 'or' and detected_lang == 'or':
        translated = translate_text(response, 'or')
        response = translated if translated != response else response + " (Please try in English or rephrase in Odia for better accuracy)"
    
    print(f"DEBUG - Response: {response[:50]}... | New Mode: {state['mode']}")
    return response, state