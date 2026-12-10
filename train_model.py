import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report


# Load dataset
df = pd.read_csv("spam.csv")

# Remove missing values
df = df.fillna("")

# Strip whitespace from label column
df["label"] = df["label"].str.strip()

# Combine subject + body
df["text"] = df["subject"] + " " + df["body"]


# Convert labels
df["label"] = df["label"].str.lower()

df["target"] = df["label"].map({
    "ham": 0,
    "spam": 1
})


# Remove invalid rows
df = df.dropna(subset=["target"])

# Check if dataset is empty
if len(df) == 0:
    raise ValueError("No valid data found. Check that your CSV contains 'label' column with 'ham' or 'spam' values.")


# Input and output
X = df["text"]
y = df["target"]


# Split dataset
# Use stratify only if dataset is large enough
if len(X) >= 10:
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )
else:
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42
    )


# TF-IDF vectorization
vectorizer = TfidfVectorizer(
    lowercase=True,
    stop_words="english",
    ngram_range=(1, 2),
    max_features=10000
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)


# Train Naive Bayes model
model = MultinomialNB()

model.fit(X_train_tfidf, y_train)


# Evaluate model
predictions = model.predict(X_test_tfidf)

accuracy = accuracy_score(y_test, predictions)

print("Model Accuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["Ham", "Spam"]
))


# Save model
with open("spam_model.pkl", "wb") as file:
    pickle.dump(model, file)


# Save vectorizer
with open("vectorizer.pkl", "wb") as file:
    pickle.dump(vectorizer, file)


print("\nModel saved successfully!")