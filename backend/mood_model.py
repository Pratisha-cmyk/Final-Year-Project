import threading

# Lazy initialization for the transformer pipeline, so server can start fast.
emotion_classifier = None
classifier_lock = threading.Lock()

def _load_emotion_classifier():
    global emotion_classifier
    from transformers import pipeline

    with classifier_lock:
        if emotion_classifier is None:
            emotion_classifier = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                top_k=None
            )


def predict_mood(text):
    if emotion_classifier is None:
        _load_emotion_classifier()

    results = emotion_classifier(text)[0]

    # Sort by highest confidence
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return {
        "predicted_mood": results[0]["label"],
        "confidence": float(results[0]["score"]),
        "all_scores": results
    }