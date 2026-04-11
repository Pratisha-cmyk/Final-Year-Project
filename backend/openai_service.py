from openai import OpenAI
from config import Config
import json
from mood_analyzer import analyze_text_locally

client = OpenAI(api_key=Config.OPENAI_API_KEY)

class OpenAIService:
    @staticmethod
    def detect_mood(text):
        """Detect user mood using hybrid analysis: local keyword logic + OpenAI + emotional interpretation"""
        try:
            local_result = analyze_text_locally(text)

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": """
    You are an emotional understanding assistant.

    Analyze the user's text and return ONLY a JSON object with:
    {
    "mood": "one of: happy, sad, anxious, stressed, calm, excited, tired, motivated, frustrated, neutral, confused, uncertain, overwhelmed, conflicted, numb",
    "secondary_mood": "optional secondary emotion or null",
    "confidence": 0.0-1.0,
    "emotional_clarity": "high/medium/low",
    "emotion_pattern": "clear/mixed/uncertain/ambiguous/numb",
    "reasoning": "brief explanation",
    "emotional_reflection": "a human-like interpretation of the user's emotional state",
    "supportive_response": "a short empathetic supportive response"
    }
    """
                    },
                    {
                        "role": "user",
                        "content": f"Analyze the emotional state from this text: {text}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.4
            )

            gpt_result = json.loads(response.choices[0].message.content)

            local_mood = local_result.get("local_mood", "neutral")
            local_confidence = local_result.get("local_confidence", 0.4)
            gpt_mood = gpt_result.get("mood", "neutral")
            gpt_confidence = gpt_result.get("confidence", 0.5)
            matched_keywords = local_result.get("matched_keywords", [])
            sentiment_score = local_result.get("sentiment_score", 0)

            negative_keywords = [
                "stressed", "overwhelmed", "tired", "sad", "anxious",
                "frustrated", "lethargic", "drained", "exhausted"
            ]

            if any(word in text.lower() for word in negative_keywords) and matched_keywords:
                final_mood = local_mood
                final_confidence = local_confidence
                reasoning = f"Local emotional keywords strongly indicate '{local_mood}'. Detected keywords: {', '.join(matched_keywords)}."
            elif local_mood == gpt_mood:
                final_mood = gpt_mood
                final_confidence = min(round((local_confidence + gpt_confidence) / 2 + 0.1, 2), 0.95)
                reasoning = f"OpenAI and local keyword analysis both suggest '{final_mood}'. Keywords detected: {', '.join(matched_keywords) if matched_keywords else 'none'}."
            else:
                final_mood = gpt_mood
                final_confidence = round((gpt_confidence + local_confidence) / 2, 2)
                reasoning = f"OpenAI suggests '{gpt_mood}' while local keyword analysis suggests '{local_mood}'. Keywords detected: {', '.join(matched_keywords) if matched_keywords else 'none'}."

            return {
                "mood": final_mood,
                "secondary_mood": gpt_result.get("secondary_mood"),
                "confidence": final_confidence,
                "emotional_clarity": gpt_result.get("emotional_clarity", "medium"),
                "emotion_pattern": gpt_result.get("emotion_pattern", "clear"),
                "reasoning": reasoning,
                "emotional_reflection": gpt_result.get(
                    "emotional_reflection",
                    f"The user seems to be experiencing {final_mood} emotions."
                ),
                "supportive_response": gpt_result.get(
                    "supportive_response",
                    "It's okay to take a moment to understand how you're feeling."
                ),
                "local_mood": local_mood,
                "local_confidence": local_confidence,
                "gpt_mood": gpt_mood,
                "gpt_confidence": gpt_confidence,
                "keyword_signals": matched_keywords,
                "sentiment_score": sentiment_score
            }

        except Exception as e:
            print("Mood detection error:", e)

            try:
                local_result = analyze_text_locally(text)
            except Exception:
                local_result = {}

            fallback_mood = local_result.get("local_mood", "neutral")

            return {
                "mood": fallback_mood,
                "secondary_mood": None,
                "confidence": local_result.get("local_confidence", 0.4),
                "emotional_clarity": "low",
                "emotion_pattern": "ambiguous",
                "reasoning": f"Fallback to local analysis because mood detection failed: {str(e)}",
                "emotional_reflection": f"The text suggests a possibly {fallback_mood} emotional state, but the emotional expression is not fully clear.",
                "supportive_response": "That's okay. Emotions can sometimes be difficult to identify clearly.",
                "local_mood": fallback_mood,
                "local_confidence": local_result.get("local_confidence", 0.4),
                "gpt_mood": "unavailable",
                "gpt_confidence": 0.0,
                "keyword_signals": local_result.get("matched_keywords", []),
                "sentiment_score": local_result.get("sentiment_score", 0)
            }

    @staticmethod
    def extract_tasks(text):
        """Extract structured tasks from unstructured text using OpenAI"""
        try:
            from datetime import datetime
            
            current_date = datetime.now().strftime("%Y-%m-%d")
            current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are a task extraction expert. Extract tasks from unstructured text and return ONLY a JSON object with a "tasks" array.

                        IMPORTANT DATE CONTEXT:
                        - Today's date: {current_date}
                        - Current date and time: {current_datetime}

                        When extracting deadlines:
                        - "today" = {current_date}
                        - "tomorrow" = the day after {current_date}
                        - "next week" = 7 days from {current_date}
                        - Relative dates should be calculated based on TODAY ({current_date})
                        - Always return dates in YYYY-MM-DD format
                        - If no deadline mentioned, use null

                        DURATION EXTRACTION RULES (STRICT):
                        - ONLY extract duration if the user EXPLICITLY mentions a time duration in the text
                        - Examples of valid duration mentions:
                        * "30 minutes", "1 hour", "2 hours", "half an hour"
                        * "take a few days", "will take 3 days", "needs 1 week"
                        * "quick 15 min task", "about 45 minutes"
                        - DO NOT guess or infer duration if not mentioned
                        - DO NOT add default durations
                        - If no duration is mentioned, set estimated_duration to null
                        - Convert all durations to minutes (e.g., "1 hour" = 60, "2 days" = 2880, "30 minutes" = 30)

                        Each task should have:
                        {{
                        "title": "task name",
                        "priority": "high/medium/low",
                        "estimated_duration": number (in minutes) OR null if not mentioned,
                        "deadline": "YYYY-MM-DD" or null,
                        "category": "work/personal/health/other"
                    }}

                    Return format: {{"tasks": [array of tasks]}}"""
                    },
                    {
                        "role": "user",
                        "content": f"Extract tasks from this text: {text}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            result = json.loads(response.choices[0].message.content)
            
            if isinstance(result, dict) and 'tasks' in result:
                tasks = result['tasks']
            elif isinstance(result, list):
                tasks = result
            else:
                return []
            
            for task in tasks:
                if task.get('deadline'):
                    deadline = task['deadline']
                    if isinstance(deadline, str) and deadline.lower() in ['today', 'tomorrow', 'now']:
                        if deadline.lower() == 'today':
                            task['deadline'] = current_date
                        elif deadline.lower() == 'tomorrow':
                            from datetime import timedelta
                            tomorrow = datetime.now() + timedelta(days=1)
                            task['deadline'] = tomorrow.strftime("%Y-%m-%d")
                        else:
                            task['deadline'] = current_date
                    elif isinstance(deadline, str):
                        try:
                            datetime.strptime(deadline, "%Y-%m-%d")
                        except ValueError:
                            try:
                                from dateutil import parser
                                parsed_date = parser.parse(deadline)
                                task['deadline'] = parsed_date.strftime("%Y-%m-%d")
                            except:
                                task['deadline'] = None
                else:
                    task['deadline'] = None
                
                if 'estimated_duration' in task:
                    duration = task.get('estimated_duration')
                    if duration is None or duration == '' or duration == 'null':
                        task['estimated_duration'] = None
                    elif isinstance(duration, (int, float)) and duration > 0:
                        task['estimated_duration'] = int(duration)
                    elif isinstance(duration, str):
                        try:
                            parsed_duration = int(float(duration))
                            if parsed_duration > 0:
                                task['estimated_duration'] = parsed_duration
                            else:
                                task['estimated_duration'] = None
                        except:
                            task['estimated_duration'] = None
                    else:
                        task['estimated_duration'] = None
                else:
                    task['estimated_duration'] = None
            
            return tasks
        except Exception as e:
            print(f"Error extracting tasks: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

    @staticmethod
    def recommend_tasks(mood, tasks):
        """Recommend tasks based on user mood"""
        try:
            tasks_json = str(tasks)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a productivity expert. Based on the user's mood, recommend which tasks they should focus on. Return ONLY a JSON object with: {\"recommended_tasks\": [task_ids], \"reasoning\": \"explanation\", \"energy_level\": \"high/medium/low\"}"
                    },
                    {
                        "role": "user",
                        "content": f"User mood: {mood}. Available tasks: {tasks_json}. Recommend tasks."
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.5
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            return {"recommended_tasks": [], "reasoning": f"Error: {str(e)}", "energy_level": "medium"}

    @staticmethod
    def predict_procrastination(task_history, user_id=None, current_task=None):
        """Predict likelihood of procrastination based on task history and task similarity"""
        try:
            from procrastination_calculator import (
                calculate_procrastination_metrics,
                calculate_procrastination_score,
                get_risk_level,
                generate_procrastination_factors,
                generate_ai_productivity_insight
            )

            metrics = calculate_procrastination_metrics(task_history, user_id=user_id, current_task=current_task)
            base_score = calculate_procrastination_score(metrics, prioritize_similarity=True)
            base_risk = get_risk_level(base_score)
            factors = generate_procrastination_factors(metrics)
            insight = generate_ai_productivity_insight(base_score, metrics)

            try:
                import os
                import pickle
                model_path = os.path.join(os.path.dirname(__file__), 'procrastination_model.pkl')
                if os.path.isfile(model_path):
                    with open(model_path, 'rb') as f:
                        clf = pickle.load(f)

                    feat = [
                        metrics.get('completion_rate', 0.0),
                        metrics.get('overdue_count', 0),
                        metrics.get('pending_ratio', 0.0)
                    ]
                    pred = clf.predict_proba([feat])[0][1]
                    base_score = round((base_score + pred) / 2, 2)
                    base_risk = get_risk_level(base_score)
                    insight = generate_ai_productivity_insight(base_score, metrics)
            except Exception:
                pass

            history_json = json.dumps(task_history) if isinstance(task_history, list) else str(task_history)
            metrics_json = json.dumps(metrics)

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a behavioral prediction expert. Analyze task completion history and calculated metrics to predict procrastination likelihood. The base score has been calculated. Provide contextual insights, factors, and personalized suggestions. Return ONLY a JSON object with: {\"likelihood\": 0.0-1.0, \"risk_level\": \"low/medium/high\", \"factors\": [\"factor1\", \"factor2\"], \"suggestions\": [\"suggestion1\", \"suggestion2\"], \"metrics_summary\": \"brief summary\"}"
                    },
                    {
                        "role": "user",
                        "content": f"Task history: {history_json}\n\nCalculated metrics: {metrics_json}\n\nBase procrastination score: {base_score} ({base_risk} risk). Analyze and provide insights."
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            result = json.loads(response.choices[0].message.content)

            result['metrics'] = metrics
            result['calculated_score'] = base_score
            result['behavioral_factors'] = factors
            result['insight'] = insight

            return result

        except Exception as e:
            try:
                from procrastination_calculator import (
                    calculate_procrastination_metrics,
                    calculate_procrastination_score,
                    get_risk_level,
                    generate_ai_productivity_insight
                )

                metrics = calculate_procrastination_metrics(task_history, user_id=user_id, current_task=current_task)
                score = calculate_procrastination_score(metrics, prioritize_similarity=True)
                risk = get_risk_level(score)
                insight = generate_ai_productivity_insight(score, metrics)

                factors = []
                if metrics['completion_rate'] < 0.5:
                    factors.append(f"Low completion rate ({metrics['completion_rate']*100:.0f}%)")
                if metrics['overdue_count'] > 0:
                    factors.append(f"{metrics['overdue_count']} overdue task(s)")
                if metrics['average_delay_days'] > 0:
                    factors.append(f"Average delay of {metrics['average_delay_days']:.1f} days")
                if metrics['high_priority_pending'] > 0:
                    factors.append(f"{metrics['high_priority_pending']} high-priority task(s) pending")

                suggestions = []
                if metrics['overdue_count'] > 0:
                    suggestions.append("Focus on completing overdue tasks first")
                if metrics['high_priority_pending'] > 0:
                    suggestions.append("Prioritize high-priority tasks")
                if metrics['completion_rate'] < 0.5:
                    suggestions.append("Break down large tasks into smaller, manageable steps")

                return {
                    "likelihood": score,
                    "risk_level": risk,
                    "factors": factors,
                    "suggestions": suggestions,
                    "metrics": metrics,
                    "calculated_score": score,
                    "behavioral_factors": factors,
                    "insight": insight
                }
            except:
                return {
                    "likelihood": 0.5,
                    "risk_level": "medium",
                    "factors": [],
                    "suggestions": [],
                    "metrics": {},
                    "calculated_score": 0.5,
                    "behavioral_factors": [],
                    "insight": "Your productivity pattern is neutral right now. Try completing one small task to build momentum."
                }