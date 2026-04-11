from collections import Counter

MOOD_KEYWORDS = {
    "happy": ["happy", "joy", "good", "great", "amazing"],
    "sad": ["sad", "down", "unhappy", "depressed"],
    "anxious": ["anxious", "nervous", "worried", "panic", "uneasy"],
    "stressed": ["stressed", "overwhelmed", "pressure", "deadline", "burned out"],
    "calm": ["calm", "peaceful", "relaxed", "stable"],
    "excited": ["excited", "thrilled", "eager", "looking forward"],
    "tired": ["tired", "sleepy", "exhausted", "drained"],
    "motivated": ["motivated", "focused", "determined", "productive"],
    "frustrated": ["frustrated", "annoyed", "angry", "stuck"],
    "neutral": ["okay", "fine", "normal"],

    # New emotional states
    "confused": ["confused", "unsure", "uncertain", "lost", "mixed up", "don't know how to feel"],
    "overwhelmed": ["overwhelmed", "too much", "can't handle", "flooded"],
    "conflicted": ["conflicted", "torn", "mixed feelings", "both happy and sad"],
    "numb": ["numb", "empty", "feel nothing", "emotionless"]
}

POSITIVE_WORDS = ["good", "great", "happy", "productive", "motivated", "excited", "calm"]
NEGATIVE_WORDS = ["sad", "anxious", "stressed", "frustrated", "tired", "overwhelmed", "worried"]

def analyze_text_locally(text):
    text_lower = text.lower()
    mood_scores = Counter()
    matched_keywords = []

    for mood, words in MOOD_KEYWORDS.items():
        for word in words:
            if word in text_lower:
                mood_scores[mood] += 1
                matched_keywords.append(word)

    positive_count = sum(1 for word in POSITIVE_WORDS if word in text_lower)
    negative_count = sum(1 for word in NEGATIVE_WORDS if word in text_lower)

    sentiment_score = positive_count - negative_count

    if mood_scores:
        predicted_mood = mood_scores.most_common(1)[0][0]
        confidence = min(0.5 + (mood_scores[predicted_mood] * 0.1), 0.9)
    else:
        predicted_mood = "neutral"
        confidence = 0.4

    return {
        "local_mood": predicted_mood,
        "local_confidence": round(confidence, 2),
        "matched_keywords": matched_keywords,
        "sentiment_score": sentiment_score
    }