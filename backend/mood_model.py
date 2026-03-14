from transformers import pipeline

# Load emotion classification model
emotion_classifier = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    top_k=None
)

def predict_mood(text):
    results = emotion_classifier(text)[0]

    # Sort by highest confidence
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return {
        "predicted_mood": results[0]["label"],
        "confidence": float(results[0]["score"]),
        "all_scores": results
    }