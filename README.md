# 🩺 Jarvis: AI Health Chatbot by Bimar Health AI

🚀 **Live App:** [jarvis-ai-health-chatbot.onrender.com](https://jarvis-ai-health-chatbot.onrender.com)

## 📌 Project Overview

Jarvis is a symptom-checker chatbot built with Python, scikit-learn, and Flask. You describe your symptoms in plain English. Jarvis asks follow-up questions, then returns the 3 most likely conditions with a description, precautions, and advice on how soon to see a doctor. The model was trained on a symptom dataset that covers 41 diseases and 131 symptoms. The system is named Bimar Health AI after the bimaristan, the hospital of the medieval Islamic world.

The base project trains a decision tree and runs a chatbot in the console and on a web page. I expanded it to ask what a clinician would ask before trusting a chatbot. Is the reported accuracy real? How well does it do when a patient mentions only one or two symptoms? Does it understand how people actually describe symptoms? Does it catch an emergency? The audit found that **4,616 of the 4,920 training rows were duplicates, and all 41 test rows also appeared in training, so the reported 100% accuracy measured memory, not skill.** With honest testing, **accuracy was 39.6% with one reported symptom and rose to 78.6% with four**, which is why Jarvis asks follow-up questions before it answers.

## 🎯 Key Features

✅ Analysis Notebook: A data audit, honest evaluation, a simple baseline, a symptom reader test, and a review of every precaution.<br>
✅ Shared Engine: One cleaned-up file (`jarvis_engine.py`) powers both the console bot and the web app, so they always give the same answer.<br>
✅ Smarter Symptom Reader: Understands everyday phrases ("throwing up", "runny nose"), negations ("no fever"), and typos.<br>
✅ Smarter Follow-up Questions: Asks the symptom that best separates the top 3 candidates.<br>
✅ Safety Layer: Red-flag symptoms such as chest pain or slurred speech stop the check and show an emergency message. Results list the top 3 conditions with honest wording, and every input is checked.<br>
✅ Reviewed Precautions: Removed unsafe or unhelpful advice and added "call 911" for emergency conditions.<br>
✅ Jarvis and Bimar Health AI Branding: A new design with a responsive layout that works on desktop and mobile.<br>
✅ Live Deployment: Hosted on Render with gunicorn.

## 📂 Repository Files

| File | Description |
|---|---|
| `Jarvis_Analysis.ipynb` | Notebook with the data audit, evaluation, symptom reader tests, and precaution review |
| `jarvis_engine.py` | Shared engine: data cleaning, model, symptom reader, follow-up questions, and safety checks |
| `app.py` | Flask web app |
| `Health_Chat_bot.py` | Console version of Jarvis |
| `templates/index.html` | Chat page |
| `static/style.css`, `static/script.js` | Page design and chat behavior |
| `static/images/bg.png` | Background banner |
| `Data/` | Training and testing symptom data |
| `MasterData/` | Symptom descriptions, precautions, and severity weights |
| `accuracy_by_symptom_count.png` | Chart saved from the notebook |
| `requirements.txt`, `.python-version` | Packages and Python version for deployment |

## 🧹 Data Preparation

- Loaded every file with relative paths, so the project runs on any computer and on Render.
- **Found heavy duplication.** Of 4,920 training rows, 4,616 were duplicates, leaving 304 unique rows. All 41 test rows were already in the training data.
- Removed a duplicate column (`fluid_overload.1`) and cleaned symptom names, such as removing stray spaces and fixing "hemmorhoids".
- Checked that every symptom in the training data has a matching description, precaution, and severity weight.
- Fixed misspelled disease names for display, for example "Osteoarthristis" to "Osteoarthritis" and "Peptic ulcer diseae" to "Peptic ulcer disease".
- Trained the final model on 303 unique cases with 131 symptoms.

## 🛠️ Skills & Tools Applied

- **Language and Environment:** Python, Visual Studio Code, Jupyter Notebook
- **Libraries:** pandas, NumPy, scikit-learn, Matplotlib, Flask, difflib
- **Machine Learning:** Random Forest, decision tree, stratified 5-fold cross-validation, most-frequent baseline
- **Natural Language:** Synonym matching, negation handling, typo matching
- **Web and Deployment:** Flask, HTML, CSS, JavaScript, gunicorn, GitHub, Render
- **Clinical Knowledge:** Red-flag symptoms, emergency triage wording, reviewing patient advice for safety

## 📈 Business Questions Answered

This project provides insights into:

- Is the reported 100% accuracy real?
- How accurate is the model when a patient reports only a few symptoms?
- Does the chatbot understand how people describe symptoms?
- Which follow-up questions help the most?
- Does the chatbot catch emergencies and give safe advice?

## 💡 Key Insights

### Base Model
- A random train/test split scored 100%, but all 1,624 test rows were already in training.
- The 41-row test file gave no honest check either, since every row was also in training.

### Honest Evaluation
- On the 303 unique cases, 5-fold cross-validation still scored 100%, against 3.3% for always guessing the most common disease. Each disease has a very clean symptom pattern in this dataset, so full-symptom accuracy says little about real patients.
- **With partial symptoms, accuracy was 39.6% with 1 symptom, 61.4% with 2, 71.9% with 3, and 78.6% with 4.**

![Accuracy by number of reported symptoms](accuracy_by_symptom_count.png)

### Symptom Reader
- The original reader understood **1 of 8** test sentences. The new reader understood **7 of 8**.

### Follow-up Questions
- Starting from one symptom, accuracy was 40.3% with no follow-ups and 40.6% with the original questions. **Questions that separate the top 3 candidates raised it to 65.3%.**

### Safety Review
- Heart attack and brain hemorrhage were marked as emergencies, and 8 red-flag symptoms now stop the check with an emergency message.
- 10 precautions across 8 diseases were removed as unsafe or unhelpful.

*Data limits: this is a small teaching dataset with 41 diseases and very clean symptom patterns. Results show associations in this data and are not clinical accuracy. Jarvis gives general health information, not a diagnosis.*

## ✅ Recommendations

- Judge a symptom checker by how it does with partial symptoms, not by full-symptom accuracy.
- Always remove duplicates and check that test rows are not in the training data.
- Ask follow-up questions that separate the leading candidates instead of asking at random.
- Check for emergencies before running any model.
- Show the top few results with careful wording rather than a single diagnosis.

## 🚀 Learning Outcomes

Building this project strengthened my skills in:

📌 Building and deploying my first AI chatbot, from notebook to live web app<br>
📌 Finding data leakage from duplicate rows and overlapping test data<br>
📌 Testing a model under realistic conditions with partial symptoms<br>
📌 Turning plain English into structured symptoms<br>
📌 Designing follow-up questions that improve accuracy<br>
📌 Adding clinical safety checks and reviewing patient advice<br>
📌 Organizing code into one shared engine used by two apps<br>
📌 Deploying a Flask app with GitHub, gunicorn, and Render

## 🔮 Next Steps

- Train on a larger, real-world dataset with more diseases and messier symptom patterns.
- Add age, sex, and medical history to the questions.
- Let users describe how symptoms changed over time.
- Have clinicians review the results and wording.
- Calibrate the probabilities so a 60% match means what it says.

## 🙌 Acknowledgment

This project taught me that a perfect score is a reason to look closer, not a reason to celebrate. Checking for duplicates, testing with fewer symptoms, and asking what happens in an emergency turned a classroom chatbot into a tool I could explain to a clinician.

## 👨‍💻 Author

**Omar Shazley**: Data Analyst | Python, Excel, SQL, and healthcare data analytics

💼 [LinkedIn](https://www.linkedin.com/in/omar-shazley-914a16b1/)<br>
💻 [GitHub Portfolio](https://github.com/Bromar95)<br>
📧 Email: [omarshazley@gmail.com](mailto:omarshazley@gmail.com)

✨ If you like this project, don't forget to ⭐ star the repo!
