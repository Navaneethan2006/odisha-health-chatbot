import warnings
warnings.filterwarnings("ignore", category=FutureWarning)  # Suppress transformers warnings

from transformers import AutoTokenizer, AutoModelForTokenClassification
from transformers import pipeline

# Common symptoms for fallback (Odisha-specific, from config)
FALLBACK_KEYWORDS = [
    "fever", "high fever", "chills", "headache", "nausea", "fatigue", "sweating", "muscle pain",
    "body pain", "diarrhea", "vomiting", "dehydration", "leg cramps", "rapid heart rate",
    "low blood pressure", "severe headache", "pain behind eyes", "joint pain", "rash", "swelling",
    "back pain", "eschar", "cough", "muscle aches", "jaundice", "red eyes", "seizures",
    "neck stiffness", "confusion", "abdominal pain", "loss of appetite", "chest pain",
    "abscess", "weight loss", "loose stools", "abdominal cramps", "severe"
]

# Lazy global load
symptom_extractor = None

def get_symptom_extractor():
    global symptom_extractor
    if symptom_extractor is None:
        try:
            tokenizer = AutoTokenizer.from_pretrained("dmis-lab/biobert-v1.1")
            model = AutoModelForTokenClassification.from_pretrained("dmis-lab/biobert-v1.1")
            symptom_extractor = pipeline("ner", model=model, tokenizer=tokenizer)
        except Exception as e:
            print(f"BioBERT load failed: {e}. Using keyword fallback.")
            symptom_extractor = None
    return symptom_extractor

def extract_symptoms(user_input):
    symptoms = []
    input_lower = user_input.lower()
    
    # Try BioBERT first
    extractor = get_symptom_extractor()
    if extractor:
        try:
            ner_results = extractor(input_lower)
            symptoms = [entity['word'].lower() for entity in ner_results if entity['entity'].startswith('B-') or entity['entity'].startswith('I-')]
        except:
            pass  # Fallback to keywords if NER fails
    
    # Fallback: Keyword matching
    for keyword in FALLBACK_KEYWORDS:
        if keyword in input_lower:
            symptoms.append(keyword)
    
    return list(set(symptoms))  # Unique symptoms