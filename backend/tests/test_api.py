import unittest
import json
from server import app
from mood_model import predict_mood
from procrastination_calculator import calculate_procrastination_metrics, calculate_procrastination_score

class BasicAPITestCase(unittest.TestCase):
    def setUp(self):
        # create a Flask test client
        self.client = app.test_client()
        self.sample_text = "I'm really frustrated and upset today."

    def test_predict_mood_direct(self):
        result = predict_mood(self.sample_text)
        self.assertIn('predicted_mood', result)
        self.assertIn('confidence', result)

    def test_mood_endpoint(self):
        # send POST /mood/detect without authentication (endpoint doesn't require auth)
        resp = self.client.post('/api/mood/detect', json={'text': self.sample_text})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('mood', data)
        self.assertIn('confidence', data)

    def test_task_extraction_endpoint(self):
        sample = "Write unit tests tomorrow and finish report in 2 hours."
        resp = self.client.post('/api/tasks/extract', json={'text': sample})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIsInstance(data.get('tasks'), list)

    def test_procrastination_calculator(self):
        # simple history
        history = [
            {'status': 'completed', 'deadline': '2026-03-01T00:00:00Z', 'completed_at': '2026-03-02T00:00:00Z', 'priority': 'high'},
            {'status': 'pending', 'deadline': '2026-03-05T00:00:00Z', 'priority': 'low'},
        ]
        metrics = calculate_procrastination_metrics(history)
        score = calculate_procrastination_score(metrics)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)

if __name__ == '__main__':
    unittest.main()
