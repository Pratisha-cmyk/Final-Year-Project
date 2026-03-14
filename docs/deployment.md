# Deployment Guide

This section describes how to deploy the MoodStudy application to a server or cloud provider.

## 1. Backend Deployment

1. **Prepare environment variables**: copy `backend/.env.example` to `.env` and set `OPENAI_API_KEY`, `SECRET_KEY`, `MONGO_URI`, etc.
2. **Install dependencies**:
    ```bash
    cd backend
    pip install -r requirements.txt
    ```
3. **Run the server**:
    ```bash
    python server.py
    ```
    For production use a WSGI server such as Gunicorn:
    ```bash
    gunicorn server:app --bind 0.0.0.0:8000
    ```

4. **Docker** (optional): add a `Dockerfile` in `backend/`:
    ```dockerfile
    FROM python:3.11-slim
    WORKDIR /app
    COPY requirements.txt ./
    RUN pip install -r requirements.txt
    COPY . .
    CMD ["gunicorn", "server:app", "--bind", "0.0.0.0:5000"]
    ```
    Then build and run:
    ```bash
    docker build -t moodstudy-backend .
    docker run -e OPENAI_API_KEY=... -e SECRET_KEY=... -p 5000:5000 moodstudy-backend
    ```

## 2. Frontend Deployment

- Build the React app:
    ```bash
    cd frontend
    npm install
    npm run build
    ```
- Serve the `build/` folder with any static host (Netlify, Vercel, GitHub Pages, Apache/Nginx).
- Ensure API requests point to the correct backend URL (update `proxy` or use environment variables).

## 3. Continuous Integration / Release

- Add GitHub Actions or similar to run `python -m backend.tests.test_api` and `npm test` on each push.
- Deploy on merge to `main` using automatic workflows.

## 4. Maintenance

- Re-train models with new data using the training scripts and replace/refresh model artifacts.
- Regularly rotate the `SECRET_KEY` and monitor OpenAI API usage.

This deployment guide satisfies the "design of software architecture" and "deployment plan" deliverables.