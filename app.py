"""
app.py
Web version of Jarvis by Bimar Health AI (Flask).
Run locally:  python app.py   then open http://127.0.0.1:5001
"""
import os
import re
import secrets
from html import escape

from flask import Flask, render_template, request, jsonify, session

import jarvis_engine as je

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

MAX_QUESTIONS = 8
RESTART_WORDS = {"restart", "start over", "reset", "new"}


def reply(text):
    return jsonify(reply=text)


def start_over():
    session.clear()
    session['step'] = 'name'
    return ("Hello, I am <b>Jarvis</b>, your AI health assistant from Bimar Health AI.\n"
            f"<i>{je.DISCLAIMER}</i>\n\nWhat is your name?")


def parse_name(text):
    """Pull the name out of answers like 'My name is Omar!' or "I'm Omar"."""
    text = re.sub(r"^(hi|hello|hey)[,!. ]*", "", text.strip(), flags=re.I)
    text = re.sub(r"^(my name is|my name's|i am|i'm|im|this is|it's|call me)\s+", "", text, flags=re.I)
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", text)
    return " ".join(w.capitalize() for w in words[:2]) or "there"


def parse_number(text, low, high):
    text = text.strip()
    if text.isdigit() and low <= int(text) <= high:
        return int(text)
    return None


def ask_next():
    """Ask the next follow-up question, or finish with the result."""
    symptoms, asked = session['symptoms'], session['asked']
    if session['n_asked'] < MAX_QUESTIONS:
        q = je.next_question(symptoms, set(asked))
        if q is not None:
            session['asked'] = asked + [q]
            session['n_asked'] += 1
            session['current_q'] = q
            session['step'] = 'followup'
            return reply(f"Do you also have <b>{je.pretty(q)}</b>? (yes/no)")
    return reply(final_result())


def final_result():
    r = je.assess(session['symptoms'], session['days'], session['severity'])
    session['step'] = 'done'
    lines = []
    if r['emergency']:
        lines.append(f"<b>{r['advice']}</b>\n")
    lead = ("Your symptoms are most consistent with:" if r['confident']
            else "I am not confident. Possibilities to discuss with a doctor include:")
    lines.append(lead)
    lines += [f"• {d} ({p:.0%} match)" for d, p in r['candidates']]
    lines.append(f"\n<b>About {r['candidates'][0][0]}:</b> {r['about']}")
    lines.append("\n<b>Suggested precautions:</b>")
    lines += [f"{i}. {p}" for i, p in enumerate(r['precautions'], 1)]
    if not r['emergency']:
        lines.append(f"\n{r['advice']}")
    lines.append(f"\n<i>{r['disclaimer']}</i>")
    lines.append(f"\nThank you, {escape(session.get('name', ''))}. Wishing you good health. "
                 "Type <b>restart</b> to begin a new check.")
    return "\n".join(lines)


@app.route('/')
def index():
    session.clear()
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    msg = (request.get_json(silent=True) or {}).get('message', '').strip()[:500]
    step = session.get('step')

    if step is None or msg.lower() in RESTART_WORDS:
        return reply(start_over())

    if step == 'name':
        session['name'] = parse_name(msg)
        session['step'] = 'symptoms'
        return reply(f"Nice to meet you, {escape(session['name'])}. "
                     "Please describe your symptoms in a sentence, for example 'fever and headache'.")

    if step == 'symptoms':
        symptoms = je.extract_symptoms(msg)
        if not symptoms:
            return reply("I could not recognize a symptom. Please try plain words, for example 'cough and tiredness'.")
        session['symptoms'] = symptoms
        session['asked'] = list(symptoms)
        session['n_asked'] = 0
        detected = ", ".join(je.pretty(s) for s in symptoms)
        if je.red_flags(symptoms):
            session['step'] = 'done'
            return reply(f"Detected: {detected}\n\n<b>{je.EMERGENCY_MESSAGE}</b>")
        session['step'] = 'days'
        return reply(f"Detected: {detected}\n\nFor how many days have you had these symptoms?")

    if step == 'days':
        days = parse_number(msg, 0, 365)
        if days is None:
            return reply("Please enter a whole number of days, from 0 to 365.")
        session['days'] = days
        session['step'] = 'severity'
        return reply("On a scale of 1 to 10, how severe do they feel?")

    if step == 'severity':
        severity = parse_number(msg, 1, 10)
        if severity is None:
            return reply("Please enter a whole number from 1 to 10.")
        session['severity'] = severity
        return ask_next()

    if step == 'followup':
        answer = msg.lower()
        if answer not in ('yes', 'y', 'no', 'n'):
            return reply("Please answer yes or no.")
        if answer in ('yes', 'y'):
            q = session['current_q']
            session['symptoms'] = session['symptoms'] + [q]
            if je.red_flags([q]):
                session['step'] = 'done'
                return reply(f"<b>{je.EMERGENCY_MESSAGE}</b>")
        return ask_next()

    # step == 'done'
    return reply("This check is complete. Type <b>restart</b> to begin a new one.")


if __name__ == '__main__':
    app.run(debug=True, port=5001)   # 5001 avoids the Mac AirPlay port (5000)
