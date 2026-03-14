"""Simple evaluation utilities for mood detection and procrastination components.

This script can be run manually to check model outputs and record basic metrics. It uses a small hardcoded dataset
for demonstration purposes; for a real evaluation, replace `labeled_mood_examples` and `task_histories` with
a proper test set.

Usage:
    python evaluate_models.py
"""
from mood_model import predict_mood
from procrastination_calculator import calculate_procrastination_metrics, calculate_procrastination_score

# small sample dataset for mood detection
labeled_mood_examples = [
    ("I am ecstatic about the results!", "joy"),
    ("I'm so tired and drained.", "tired"),
    ("I feel very anxious right now.", "anxious"),
    ("Nothing seems to matter.", "sadness"),
    ("I'm calm and relaxed.", "calm"),
]

def evaluate_mood():
    print("Evaluating mood detection on sample data")
    correct = 0
    for text, label in labeled_mood_examples:
        res = predict_mood(text)
        pred = res.get('predicted_mood', '').lower()
        print(f"{text} -> {pred} (confidence {res.get('confidence'):.2f})")
        if label in pred:
            correct += 1
    acc = correct / len(labeled_mood_examples)
    print(f"Accuracy: {acc:.2f} ({correct}/{len(labeled_mood_examples)})")

# sample history for procrastination
sample_history = [
    {'status': 'completed', 'deadline': '2026-03-01T00:00:00Z', 'completed_at': '2026-03-01T01:00:00Z', 'priority': 'high'},
    {'status': 'completed', 'deadline': '2026-03-02T00:00:00Z', 'completed_at': '2026-03-03T00:00:00Z', 'priority': 'low'},
    {'status': 'pending', 'deadline': '2026-03-05T00:00:00Z', 'priority': 'high'},
]

def evaluate_procrastination():
    metrics = calculate_procrastination_metrics(sample_history)
    score = calculate_procrastination_score(metrics)
    print("Procrastination metrics:", metrics)
    print(f"Score: {score}")

if __name__ == '__main__':
    evaluate_mood()
    print("---")
    evaluate_procrastination()
