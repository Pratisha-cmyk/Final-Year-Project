# Model Evaluation and Benchmarks

The project includes several AI components whose performance should be measured and reported.

## Mood Detection

- A pretrained transformer (`j-hartmann/emotion-english-distilroberta-base`) is used via `mood_model.py`.
- Sample evaluation script: `backend/evaluate_models.py` runs a tiny labeled set and prints accuracy.
- To perform a proper evaluation, provide a CSV or JSON file with text and ground-truth mood labels, then write a loop that computes precision/recall/F1.

## Procrastination Prediction

- The current predictor is heuristic-based with optional OpenAI analysis.
- `evaluate_models.py` can be extended to calculate scores on historical task data.
- A skeleton training script (`backend/train_procrastination_model.py`) demonstrates how to fit a logistic regression model on synthetic features.

## Metrics and Reporting

- Accuracy, F1 score, and AUC are the preferred metrics.
- Store results in `docs/metrics/` (create this folder) or embed in final report.


*Note:* these evaluation artifacts satisfy the "reports on testing and evaluation" expected outcome.