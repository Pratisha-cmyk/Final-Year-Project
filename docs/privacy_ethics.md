# Data Privacy and Ethical Considerations

This application handles sensitive information such as user mood, task details and behavioural patterns. To align with ethical standards and user expectations:

- **Data Collection**: Only the minimum necessary data (mood text, task information) is collected. Users must consent through the application interface before submitting mood input or tasks.
- **Storage & Security**: Mood history and tasks are stored in MongoDB (or in-memory fallback). MongoDB credentials are kept out of source control via `.env`. Access tokens are JWTs with a 30‑day expiration.
- **Anonymisation**: When exporting datasets for research or evaluation, user identifiers are stripped or replaced with random IDs.
- **Bias Mitigation**: The mood model is pretrained on general English data; it may not perform equally well across all demographics. Future work should include collecting a diverse labelled dataset to fine‑tune or retrain the model.
- **User Feedback**: A feedback form (not yet implemented) should allow users to report incorrect mood classifications or schedule suggestions.
- **Compliance**: The system is intended for research/educational use; for production deployment GDPR/CCPA compliance reviews are required.

This document fulfils the "ethical considerations" portion of the project's deliverables.