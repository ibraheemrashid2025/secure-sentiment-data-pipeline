"""Small, reproducible TF-IDF + Logistic Regression training helper."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from src.evaluate import classification_metrics


def fit_and_evaluate(training, test, seed=2026):
    if training.empty:
        raise ValueError("No accepted training records remain after preprocessing.")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True, max_features=30000)
    train_x = vectorizer.fit_transform(training["review_text"])
    model = LogisticRegression(max_iter=1000, random_state=seed)
    model.fit(train_x, training["training_label"])
    predictions = model.predict(vectorizer.transform(test["review_text"]))
    return model, vectorizer, classification_metrics(test["training_label"], predictions)
