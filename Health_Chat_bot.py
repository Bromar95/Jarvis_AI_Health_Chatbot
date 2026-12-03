"""
Health_Chat_bot.py
Console version of Jarvis by Bimar Health AI. Run it in the VS Code terminal:
    python Health_Chat_bot.py
"""
import jarvis_engine as je


def ask_number(prompt, low, high):
    while True:
        answer = input(prompt).strip()
        if answer.isdigit() and low <= int(answer) <= high:
            return int(answer)
        print(f"   Please enter a whole number from {low} to {high}.")


def ask_yes_no(prompt):
    while True:
        answer = input(prompt).strip().lower()
        if answer in ('yes', 'y', 'no', 'n'):
            return answer in ('yes', 'y')
        print("   Please answer yes or no.")


def chatbot():
    print("Jarvis, your AI health assistant from Bimar Health AI")
    print(je.DISCLAIMER, "\n")

    name = input("What is your name? ").strip() or "there"

    symptoms = []
    while not symptoms:
        symptoms = je.extract_symptoms(input("Describe your symptoms in a sentence: "))
        if not symptoms:
            print("   I could not recognize a symptom. Try plain words, for example 'fever and headache'.")
    print("Detected:", ", ".join(je.pretty(s) for s in symptoms))

    if je.red_flags(symptoms):
        print("\n" + je.EMERGENCY_MESSAGE)
        return

    days = ask_number("For how many days have you had these symptoms? ", 0, 365)
    severity = ask_number("On a scale of 1 to 10, how severe do they feel? ", 1, 10)

    asked = set(symptoms)
    for _ in range(8):
        q = je.next_question(symptoms, asked)
        if q is None:
            break
        asked.add(q)
        if ask_yes_no(f"Do you also have {je.pretty(q)}? (yes/no) "):
            symptoms.append(q)
            if je.red_flags([q]):
                print("\n" + je.EMERGENCY_MESSAGE)
                return

    result = je.assess(symptoms, days, severity)
    print("\n---------------- Result ----------------")
    if result['emergency']:
        print(result['advice'])
    lead = "Your symptoms are most consistent with" if result['confident'] else \
           "I am not confident. Possibilities to discuss with a doctor include"
    print(lead + ":")
    for disease, p in result['candidates']:
        print(f"   {disease} ({p:.0%} match)")
    print("\nAbout", result['candidates'][0][0] + ":", result['about'])
    print("\nSuggested precautions:")
    for i, p in enumerate(result['precautions'], 1):
        print(f"   {i}. {p}")
    if not result['emergency']:
        print("\n" + result['advice'])
    print("\n" + result['disclaimer'])
    print(f"\nThank you, {name}. Wishing you good health.")


if __name__ == "__main__":
    chatbot()