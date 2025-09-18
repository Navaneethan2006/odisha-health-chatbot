ODISHA_DISEASES = {
    "malaria": ["fever", "chills", "headache", "nausea", "fatigue", "sweating", "muscle pain"],
    "cholera": ["diarrhea", "vomiting", "dehydration", "leg cramps", "rapid heart rate", "low blood pressure"],
    "dengue": ["high fever", "severe headache", "pain behind eyes", "joint pain", "muscle pain", "rash", "nausea"],
    "chikungunya": ["fever", "joint pain", "headache", "muscle pain", "rash", "swelling", "back pain"],
    "scrub typhus": ["fever", "headache", "muscle pain", "rash", "eschar", "chills", "cough"],
    "leptospirosis": ["fever", "headache", "muscle aches", "vomiting", "jaundice", "red eyes"],
    "japanese encephalitis": ["fever", "headache", "vomiting", "seizures", "neck stiffness", "confusion"],
    "viral hepatitis a": ["jaundice", "fatigue", "abdominal pain", "loss of appetite", "nausea", "fever"],
    "melioidosis": ["fever", "cough", "chest pain", "abscess", "weight loss", "headache"],
    "diarrhea": ["loose stools", "abdominal cramps", "nausea", "dehydration", "fever"]
}

DECISION_TREE = {
    "fever": {
        "questions": [
            "How long have you had the fever? (e.g., days)",
            "Do you have chills, headache, or joint pain?",
            "Any rash, vomiting, or dehydration signs?"
        ],
        "likely_diseases": ["malaria", "dengue", "chikungunya"]
    },
    "diarrhea": {
        "questions": [
            "Is it watery or bloody? How many times a day?",
            "Any vomiting or dehydration (dry mouth, dizziness)?",
            "Recent travel or contaminated water?"
        ],
        "likely_diseases": ["cholera", "diarrhea"]
    },
    "headache": {
        "questions": [
            "Is it severe or behind the eyes?",
            "Any fever, neck stiffness, or confusion?",
            "Joint pain or recent mosquito bite?"
        ],
        "likely_diseases": ["dengue", "scrub typhus"]
    },
    "pain": {
        "questions": [
            "Where is the pain (e.g., joint, muscle, abdomen)?",
            "Any fever or swelling?",
            "How severe on a scale of 1-10?"
        ],
        "likely_diseases": ["chikungunya", "leptospirosis"]
    },
    "default": {
        "questions": ["Can you describe your main symptom?", "Any other symptoms like fever or pain?", "How severe is it (mild/moderate/severe)?"],
        "likely_diseases": ["malaria", "cholera", "dengue"]
    }
}

RED_FLAGS = ["seizure", "seizures", "chest pain", "shortness of breath", "confusion", "bleeding", "high fever over 104", "severe dehydration"]

LANGUAGES = {
    "en": "English",
    "or": "Odia"
}

EMERGENCY_CONTACTS = [
    "Ambulance: 108",
    "Health Helpline: 104",
    "Odisha Health Dept: +91-674-2390469"
]

MOCK_GOV_API = "https://health.odisha.gov.in/api"

DISCLAIMER = "Note: This is for awareness only—not medical advice. Consult a doctor immediately."