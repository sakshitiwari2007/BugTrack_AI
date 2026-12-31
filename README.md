# 🐞 BugTrack AI – Software Bug Classification Using Machine Learning

## 📌 Project Overview
BugTrack AI is a web-based application that uses Machine Learning to automatically classify software bugs based on their descriptions.

It helps users report bugs, identify bug categories, view priority levels, and track bug status.

## ✨ Features
- User Registration and Login
- Submit software bug reports
- Automatic AI-based bug classification
- Bug priority identification
- Dashboard with bug statistics
- Bug history management
- Open and Closed bug tracking

## 🛠️ Technologies Used
- Python
- Flask
- Machine Learning
- Scikit-learn
- TF-IDF
- Multinomial Naive Bayes
- SQLite
- HTML
- CSS

## 🤖 Machine Learning
The project uses TF-IDF for text feature extraction and Multinomial Naive Bayes for bug classification.

Bug categories:
- Crash Bug
- Functional Bug
- Performance Bug
- UI Bug

## 📂 Project Structure
```text
BugTrack_AI/
│
├── app.py
├── train_model.py
├── dataset/
│   └── bug_dataset.csv
├── models/
│   └── bug_model.pkl
├── static/
│   ├── bugs.css
│   ├── dashboard.css
│   ├── report.css
│   └── style.css
└── templates/
    ├── bugs.html
    ├── dashboard.html
    ├── login.html
    ├── register.html
    └── report.html
```

## ▶️ How to Run
1. Install Python.
2. Install the required libraries:
   `pip install flask pandas scikit-learn`
3. Run the application:
   `python app.py`
4. Open your browser and visit:
   `http://127.0.0.1:5000`

## 🎥 Project Demo
[▶ Watch BugTrack AI Demo](https://drive.google.com/file/d/1Zg_NXW6K2soEAGwA7Jql6JZns3xUzBQD/view?usp=drive_link)

## 👩‍💻 Developer
**Sakshi Tiwari**

BCA – Akshara Degree College  
Academic Year: 2026–2027
