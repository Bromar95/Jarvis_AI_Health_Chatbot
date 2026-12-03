"""
jarvis_engine.py
Shared engine for Jarvis by Bimar Health AI.
Used by the console bot, the notebook, and the web app (app.py).
Jarvis gives health information, not a diagnosis.
"""
import re
from difflib import get_close_matches

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# ------------------ 1. Load and clean the data ------------------
NAME_FIXES = {'Dimorphic hemmorhoids(piles)': 'Dimorphic hemorrhoids(piles)'}


def clean_symptom(name):
    return name.strip().replace(' ', '')


def clean_disease(name):
    name = name.strip()
    return NAME_FIXES.get(name, name)


training = pd.read_csv('Data/Training.csv')
training = training.drop(columns='fluid_overload.1', errors='ignore')
training.columns = [clean_symptom(c) if c != 'prognosis' else c for c in training.columns]
training['prognosis'] = training['prognosis'].map(clean_disease)

unique = training.drop_duplicates()            # 303 unique cases
SYMPTOMS = [c for c in unique.columns if c != 'prognosis']

desc = pd.read_csv('MasterData/symptom_Description.csv', header=None, names=['disease', 'description'])
desc['disease'] = desc['disease'].map(clean_disease)
DESCRIPTIONS = dict(zip(desc['disease'], desc['description'].str.strip().str.replace(' — ', ', ').str.replace('—', ', ')))

# Clean names shown to users (the model keeps its original labels)
DISPLAY_NAMES = {
    '(vertigo) Paroymsal  Positional Vertigo': 'Benign Paroxysmal Positional Vertigo (BPPV)',
    'Osteoarthristis': 'Osteoarthritis',
    'Peptic ulcer diseae': 'Peptic ulcer disease',
    'Dimorphic hemorrhoids(piles)': 'Hemorrhoids (piles)',
    'hepatitis A': 'Hepatitis A',
    'Paralysis (brain hemorrhage)': 'Brain hemorrhage (stroke)',
}


def display_name(disease):
    return DISPLAY_NAMES.get(disease, disease)

sev = pd.read_csv('MasterData/Symptom_severity.csv', header=None, names=['symptom', 'weight'])
sev['symptom'] = sev['symptom'].map(clean_symptom)
sev = sev.drop_duplicates('symptom', keep='first')   # keeps fluid_overload = 6
SEVERITY = dict(zip(sev['symptom'], sev['weight']))

# ------------------ 2. Model ------------------
model = RandomForestClassifier(n_estimators=300, random_state=42)
model.fit(unique[SYMPTOMS], unique['prognosis'])
PROFILE = unique.groupby('prognosis')[SYMPTOMS].mean()   # how often each symptom appears per disease


def to_vector(symptoms):
    return pd.DataFrame([[1 if s in symptoms else 0 for s in SYMPTOMS]], columns=SYMPTOMS)


def top_candidates(symptoms, n=3):
    proba = model.predict_proba(to_vector(symptoms))[0]
    order = np.argsort(proba)[::-1][:n]
    return [(model.classes_[i], float(proba[i])) for i in order]


# ------------------ 3. Symptom reader ------------------
SYNONYMS = {
    "high fever": "high_fever", "high temperature": "high_fever",
    "fever": "mild_fever", "temperature": "mild_fever", "feverish": "mild_fever",
    "loose motions": "diarrhoea", "loose motion": "diarrhoea", "diarrhea": "diarrhoea",
    "sore throat": "throat_irritation", "throat is sore": "throat_irritation", "throat pain": "throat_irritation",
    "stomach ache": "stomach_pain", "tummy pain": "stomach_pain",
    "short of breath": "breathlessness", "shortness of breath": "breathlessness", "can't breathe": "breathlessness",
    "body ache": "muscle_pain", "body aches": "muscle_pain",
    "dizzy": "dizziness", "tired": "fatigue", "exhausted": "fatigue",
    "coughing": "cough", "throwing up": "vomiting", "threw up": "vomiting",
    "itchy": "itching", "rash": "skin_rash", "runny nose": "runny_nose", "sneezing": "continuous_sneezing",
}
assert all(v in SYMPTOMS for v in SYNONYMS.values()), "a synonym points to a name the model does not know"

NEGATIONS = {"no", "not", "without", "never", "dont", "don't", "denies", "none"}
PHRASES = {s.replace("_", " "): s for s in SYMPTOMS}
PHRASES.update(SYNONYMS)


def _is_negated(text, start):
    before = re.findall(r"[\w']+", text[:start])[-3:]
    return any(w in NEGATIONS for w in before)


def extract_symptoms(user_input):
    text = " " + user_input.lower().replace("-", " ") + " "
    found, negated = set(), set()
    for phrase in sorted(PHRASES, key=len, reverse=True):          # longest first
        for m in re.finditer(r"\b" + re.escape(phrase) + r"\b", text):
            (negated if _is_negated(text, m.start()) else found).add(PHRASES[phrase])
            text = text[:m.start()] + " " * len(phrase) + text[m.end():]
    single = [p for p in PHRASES if " " not in p]
    for w in re.findall(r"[a-z]+", text):                          # typo handling
        close = get_close_matches(w, single, n=1, cutoff=0.85)
        if close and len(w) > 4:
            found.add(PHRASES[close[0]])
    return sorted(found - negated)


def pretty(symptom):
    return symptom.replace("_", " ")


# ------------------ 4. Follow-up questions ------------------
def next_question(symptoms, asked):
    """The symptom that best separates the current top 3 candidates, or None."""
    top3 = [d for d, _ in top_candidates(symptoms, 3)]
    p = PROFILE.loc[top3]
    spread = (p.max() - p.min()).drop([s for s in asked if s in SYMPTOMS])
    spread = spread[spread > 0].sort_values(ascending=False)
    return spread.index[0] if len(spread) else None


# ------------------ 5. Safety ------------------
EMERGENCY_DISEASES = {'Heart attack', 'Paralysis (brain hemorrhage)'}

RED_FLAG_SYMPTOMS = {
    'chest_pain': 'chest pain',
    'weakness_of_one_body_side': 'weakness on one side of the body',
    'slurred_speech': 'slurred speech',
    'altered_sensorium': 'confusion or reduced alertness',
    'coma': 'unresponsiveness',
    'blood_in_sputum': 'coughing up blood',
    'stomach_bleeding': 'stomach bleeding',
    'acute_liver_failure': 'signs of liver failure',
}

EMERGENCY_MESSAGE = ("This may be an emergency. Call 911 or go to the nearest emergency "
                     "department now. Do not wait for an online assessment.")

DISCLAIMER = ("Jarvis gives general health information, not a diagnosis. "
              "Always consult a qualified clinician about your symptoms.")


def red_flags(symptoms):
    return [RED_FLAG_SYMPTOMS[s] for s in symptoms if s in RED_FLAG_SYMPTOMS]


# Reviewed precautions (see Jarvis_Analysis.ipynb, clinical review)
REMOVED = {
    'Heart attack': {'chew or swallow asprin'},
    'Paralysis (brain hemorrhage)': {'massage', 'exercise', 'eat healthy'},
    'Hepatitis C': {'vaccination'},
    'Psoriasis': {'stop bleeding using pressure'},
    'Hypertension': {'salt baths'},
    'Dengue': {'drink papaya leaf juice'},
    'Impetigo': {'use antibiotics'},
    'Typhoid': {'antiboitic therapy'},
}

prec = pd.read_csv('MasterData/symptom_precaution.csv', header=None, names=['disease', 'p1', 'p2', 'p3', 'p4'])
prec['disease'] = prec['disease'].map(clean_disease)
PRECAUTIONS = {}
for _, row in prec.iterrows():
    d = row['disease']
    items = [str(p).strip() for p in row[['p1', 'p2', 'p3', 'p4']] if pd.notna(p) and str(p).strip()]
    items = [p for p in items if p not in REMOVED.get(d, set())]
    if d in EMERGENCY_DISEASES:
        items = ['Call 911 or go to the nearest emergency department now'] + [p for p in items if p != 'consult doctor']
    elif not any('consult' in p or 'doctor' in p or 'hospital' in p for p in items):
        items.append('consult a doctor if symptoms persist or worsen')
    PRECAUTIONS[d] = items


# ------------------ 6. Urgency advice ------------------
def urgency_advice(symptoms, days, severity_1_to_10):
    """Combine symptom severity weights with duration and the patient's own rating."""
    weight = sum(SEVERITY.get(s, 0) for s in symptoms)
    score = weight * days / max(len(symptoms), 1)
    if severity_1_to_10 >= 8 or score > 13:
        return "Please see a doctor soon, within the next day."
    return "This may be manageable at home, but see a doctor if it gets worse or does not improve."


# ------------------ 7. Final result ------------------
def assess(symptoms, days, severity_1_to_10):
    """Returns a dict the console bot and the web app can both display."""
    candidates = top_candidates(symptoms, 3)
    best, best_p = candidates[0]
    flags = red_flags(symptoms)
    emergency = bool(flags) or best in EMERGENCY_DISEASES
    return {
        'emergency': emergency,
        'red_flags': flags,
        'confident': best_p >= 0.5 and len(symptoms) >= 2,
        'candidates': [(display_name(d), p) for d, p in candidates],
        'about': DESCRIPTIONS.get(best, ''),
        'precautions': PRECAUTIONS.get(best, []),
        'advice': EMERGENCY_MESSAGE if emergency else urgency_advice(symptoms, days, severity_1_to_10),
        'disclaimer': DISCLAIMER,
    }
