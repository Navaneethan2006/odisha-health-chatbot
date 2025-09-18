import json
import numpy as np
from config.config import ODISHA_DISEASES, RED_FLAGS, DECISION_TREE, DISCLAIMER

def load_outbreaks():
    try:
        with open('data/outbreaks.json', 'r') as f:
            return json.load(f)['outbreaks']
    except:
        return []

outbreaks = load_outbreaks()

def predict_disease(symptoms, chief_complaint="default", raw_input=""):
    if not symptoms:
        return None, 0, "Please describe your symptoms.", False
    
    symptoms_lower = [s.lower() for s in symptoms]
    # Check red-flags in symptoms and raw input
    for flag in RED_FLAGS:
        if flag in raw_input.lower() or any(flag in s for s in symptoms_lower):
            return None, 100, "Emergency detected! Call 108 or visit a hospital now.", True
    
    tree = DECISION_TREE.get(chief_complaint.lower(), DECISION_TREE["default"])
    likely_diseases = tree["likely_diseases"]
    
    scores = {}
    for disease in likely_diseases:
        disease_symptoms = [ds.lower() for ds in ODISHA_DISEASES[disease]]
        match_count = sum(1 for s in symptoms_lower if s in disease_symptoms)
        scores[disease] = (match_count / len(disease_symptoms)) if len(disease_symptoms) > 0 else 0
    
    max_score = max(scores.values(), default=0)
    if max_score < 0.25:
        return None, 0, "Need more details for a reliable assessment.", False
    
    predicted_disease = max(scores, key=scores.get)
    confidence = round(max_score * 100)
    severity = "High" if confidence > 70 else "Medium"
    
    advice_dict = {
        "malaria": "Rest, stay hydrated, use mosquito nets. Suggestion: Paracetamol for fever; get tested at PHC.",
        "cholera": "Drink ORS, avoid contaminated water. Suggestion: Antibiotics if prescribed; rehydrate urgently.",
        "dengue": "Rest, fluids, monitor for bleeding. Suggestion: Paracetamol (no aspirin); eliminate mosquito breeding.",
        "chikungunya": "Pain relief, joint rest. Suggestion: Paracetamol; mosquito control.",
        "scrub typhus": "Antibiotics like doxycycline. Suggestion: Avoid bushy areas.",
        "leptospirosis": "Antibiotics, rest. Suggestion: Avoid flood water.",
        "japanese encephalitis": "Supportive care. Suggestion: Vaccination in endemic areas.",
        "viral hepatitis a": "Rest, hydration. Suggestion: Vaccination, hand hygiene.",
        "melioidosis": "Antibiotics. Suggestion: Avoid soil if at risk.",
        "diarrhea": "ORS, zinc. Suggestion: Handwashing, safe water."
    }
    advice = advice_dict.get(predicted_disease, "See a doctor for personalized advice.") + f" Severity: {severity}."
    
    emergency = severity == "High"
    if emergency:
        advice += " Visit hospital immediately!"
    
    for outbreak in outbreaks:
        if outbreak['disease'] == predicted_disease.lower():
            advice += f" Outbreak Alert: {outbreak['details']}"
    
    advice += f" {DISCLAIMER}"
    
    return predicted_disease, confidence, advice, emergency