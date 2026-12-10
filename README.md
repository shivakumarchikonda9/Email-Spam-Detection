📌 Project Overview

Email Spam Detection is a Machine Learning project that identifies whether an email message is Spam or Not Spam (Ham) using Natural Language Processing (NLP) techniques.

The system analyses email content, extracts meaningful text features, and uses a trained Machine Learning model to classify messages.

A user-friendly web interface is developed using Streamlit, allowing users to enter email messages and instantly check their classification.

🎯 Project Objectives

Detect spam and unwanted email messages.

Classify emails into Spam and Not Spam categories.

Apply Machine Learning algorithms for text classification.

Use NLP techniques for email text processing.

Develop an interactive web application using Streamlit.

Explore automated email security solutions.

🚀 Features

Email spam classification.

Text preprocessing and feature extraction.

TF-IDF vectorization.

Machine Learning-based prediction.

Interactive Streamlit dashboard.

Real-time email message testing.
🛠️ Technologies Used

Technology

Purpose

Python

Programming language

Pandas

Dataset processing

NumPy

Numerical operations

Scikit-learn

Machine Learning

NLP

Text processing

TF-IDF

Feature extraction

Streamlit

Web application

Pickle

Model serialization

📂 Project Structure

Email-Spam-Detection/
│
├── email/
│
├── app.py
├── train_model.py
├── spam.csv
├── vectorizer.pkl
├── requirements.txt
├── GMAIL_SETUP.md
├── README.md
│
└── .gitignore

⚙️ Installation and Setup

1. Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate to the Project Folder

cd "new email.com"

3. Create a Virtual Environment

python -m venv venv

4. Activate the Virtual Environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

5. Install Dependencies

pip install -r requirements.txt

🧠 Model Training

Train the machine learning model using:

python train_model.py

The training script processes the email dataset, extracts text features, trains the classifier, and saves the required model components.

▶️ Run the Application

Start the Streamlit application:

streamlit run app.py

Open your browser and visit:

http://localhost:8501

🧪 Sample Predictions

Example 1: Spam Email

Input:

"Congratulations! You have won a free prize. Click here to claim your reward!"

Expected Output:

🚨 Spam Email

Example 2: Normal Email

Input:

"Hello, please find the meeting schedule attached. See you tomorrow."

Expected Output:

✅ Not Spam

Note: Actual predictions depend on the trained model.

🔮 Future Enhancements

Improve classification accuracy.

Integrate Gmail API for email analysis.

Implement phishing email detection.

Support multilingual email classification.

Improve the user interface.

Add prediction confidence scores.

Develop real-time spam monitoring.

🔒 Security Note

Never upload sensitive authentication files to GitHub.

Keep the following files private:

credentials.json

gmail_token.json

Add them to .gitignore before uploading your project.

🎓 Learning Outcomes

Understanding Machine Learning workflows.

Working with Natural Language Processing.

Implementing TF-IDF feature extraction.

Training text classification models.

Developing interactive applications using Streamlit.

Managing Python virtual environments.

👨‍💻 Project Information

Project: Email Spam Detection System

Domain: Machine Learning & Natural Language Processing

Language: Python

Framework: Streamlit

IDE: Visual Studio Code
