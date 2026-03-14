"""Example script to train a simple procrastination prediction model.

Currently uses synthetic data; replace with real user task history dataset if available.
Outputs a pickled scikit-learn model for later use.

Usage:
    python train_procrastination_model.py
"""
import pickle
import random
from sklearn.linear_model import LogisticRegression
from procrastination_calculator import calculate_procrastination_metrics

# generate synthetic dataset: each row is a feature vector with a binary label (1 = procrastinated)
def synthetic_data(num_samples=100):
    X = []
    y = []
    for _ in range(num_samples):
        # simple random features: completion_rate, overdue_count, pending_ratio
        completion = random.uniform(0, 1)
        overdue = random.randint(0, 5)
        pending = random.uniform(0, 1)
        label = 1 if (completion < 0.5 or overdue > 1) else 0
        X.append([completion, overdue, pending])
        y.append(label)
    return X, y

if __name__ == '__main__':
    X, y = synthetic_data(500)
    clf = LogisticRegression()
    clf.fit(X, y)
    with open('procrastination_model.pkl', 'wb') as f:
        pickle.dump(clf, f)
    print('Trained logistic regression model and saved to procrastination_model.pkl')
