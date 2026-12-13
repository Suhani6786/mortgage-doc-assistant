import joblib
import pandas as pd
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline

# 1. Load the labeled questions
df = pd.read_csv("data/topic_data.csv")
print("Questions per topic:")
print(df["topic"].value_counts(), "\n")

# 2. Split: 75% to train, 25% held back to test
X_train, X_test, y_train, y_test = train_test_split(
    df["question"], df["topic"],
    test_size=0.25, stratify=df["topic"], random_state=42,
)

# 3. Model = TF-IDF (text -> numbers) + Logistic Regression (classifier)
model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), stop_words="english"),
    LogisticRegression(max_iter=1000),
)
model.fit(X_train, y_train)

# 4. Evaluate on the held-out test set
pred = model.predict(X_test)
print(f"Test accuracy: {accuracy_score(y_test, pred):.2f}\n")
print(classification_report(y_test, pred, zero_division=0))

labels = sorted(df["topic"].unique())
print("Confusion matrix (rows = true, columns = predicted):")
print(pd.DataFrame(confusion_matrix(y_test, pred, labels=labels),
                   index=labels, columns=labels), "\n")

# 5. Cross-validation: train/test 5 different ways for a more reliable score
scores = cross_val_score(model, df["question"], df["topic"], cv=5)
print(f"5-fold cross-validation accuracy: {scores.mean():.2f} (+/- {scores.std():.2f})\n")

# 6. Train on ALL data and save the final model
model.fit(df["question"], df["topic"])
joblib.dump(model, "models/topic_model.joblib")
print("Saved model to models/topic_model.joblib\n")

# 7. Try it on new questions it has never seen
for q in ["Do I really need a big down payment?",
          "My lender sold my loan, who do I pay now?",
          "Is a 30 year fixed better than an adjustable loan?"]:
    probs = model.predict_proba([q])[0]
    best = probs.argmax()
    print(f"{q}\n  -> {model.classes_[best]} ({probs[best]:.0%} confident)")
