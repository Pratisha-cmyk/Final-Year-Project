import re

TASK_PATTERNS = [
    r"\bneed to\s+([a-zA-Z0-9\s']+)",
    r"\bhave to\s+([a-zA-Z0-9\s']+)",
    r"\bshould\s+([a-zA-Z0-9\s']+)",
    r"\bmust\s+([a-zA-Z0-9\s']+)"
]

EMOTION_ONLY_PHRASES = [
    "i feel sleepy",
    "i feel tired",
    "i am tired",
    "i am sleepy",
    "i don't know",
    "i dont know",
    "i don't know if",
    "i dont know if",
    "i feel overwhelmed",
    "i feel stressed"
]

SELF_CARE_WORDS = ["sleep", "rest", "shower", "eat"]
WORK_WORDS = ["assignment", "assignments", "study", "revise", "submit", "work", "task"]
TIME_WORDS = ["today", "tomorrow", "at ", "before", "by ", "deadline", "due"]

def clean_task_text(task_text):
    task_text = task_text.strip(" .,!?")
    task_text = re.sub(r"\s+", " ", task_text)
    return task_text

def is_real_task(task_text):
    lower = task_text.lower().strip()

    if not lower:
        return False

    if any(phrase in lower for phrase in EMOTION_ONLY_PHRASES):
        return False

    if len(lower) < 3:
        return False

    if lower.startswith("go out"):
        return True

    if any(word in lower for word in SELF_CARE_WORDS + WORK_WORDS):
        return True

    return False

def infer_category(task_text):
    lower = task_text.lower()
    if any(word in lower for word in SELF_CARE_WORDS):
        return "health"
    if any(word in lower for word in WORK_WORDS):
        return "work"
    return "other"

def infer_priority(task_text, context):
    lower = task_text.lower()

    if "assignment" in lower or "submit" in lower:
        if context.get("urgency"):
            return "high"
        return "medium"

    if any(word in lower for word in ["sleep", "rest", "shower"]):
        if context.get("energy") == "low":
            return "high"
        return "medium"

    if "go out" in lower:
        return "high"

    return "medium"

def extract_tasks_locally(text):
    text_lower = text.lower()
    extracted = []
    seen = set()

    for pattern in TASK_PATTERNS:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            parts = re.split(r"\band\b|\bbut\b|,", match)
            for part in parts:
                task = clean_task_text(part)
                if is_real_task(task) and task not in seen:
                    seen.add(task)
                    extracted.append(task)

    # Special handling for direct phrases
    extra_checks = [
        "go out at 2",
        "wake up early tomorrow",
        "take a shower",
        "do my assignments",
        "sleep",
        "rest"
    ]

    for phrase in extra_checks:
        if phrase in text_lower and phrase not in seen:
            seen.add(phrase)
            extracted.append(phrase)

    context = detect_context(text)

    tasks = []
    for task in extracted:
        tasks.append({
            "title": task,
            "category": infer_category(task),
            "priority": infer_priority(task, context),
            "estimated_duration": None,
            "deadline": infer_deadline(task, text_lower)
        })

    return tasks

def infer_deadline(task_text, full_text):
    lower = task_text.lower()

    if "tomorrow" in lower or "tomorrow" in full_text:
        return "tomorrow"

    if "at 2" in lower:
        return "today"

    return None

def detect_context(text):
    text = text.lower()

    context = {
        "energy": "medium",
        "stress": "medium",
        "urgency": False
    }

    if any(word in text for word in ["tired", "sleepy", "exhausted", "lethargic", "drained"]):
        context["energy"] = "low"

    if any(word in text for word in ["overwhelmed", "stressed", "too much", "confused"]):
        context["stress"] = "high"

    if any(word in text for word in ["tomorrow", "deadline", "urgent", "due", "at 2", "before going out"]):
        context["urgency"] = True

    return context

def generate_followup_questions(tasks, context):
    questions = []

    titles = " ".join([t["title"].lower() for t in tasks])

    if "assignment" in titles:
        questions.append("How many assignments do you have?")
        questions.append("Which assignment is due first?")

    if context["energy"] == "low":
        questions.append("Are you too tired to focus right now, or can you still do one short study session?")

    if "go out" in titles:
        questions.append("How long do you have before you need to go out?")

    questions.append("Do you want to finish one important task first, or just do the easiest next step for now?")

    return questions[:5]

def score_tasks(tasks, context):
    scored = []

    for task in tasks:
        score = 0
        title = task["title"].lower()

        if "assignment" in title:
            score += 4

        if "go out" in title:
            score += 3

        if task.get("priority") == "high":
            score += 3

        if context["urgency"]:
            score += 2

        if context["energy"] == "low" and any(word in title for word in ["sleep", "rest", "shower"]):
            score += 2

        scored.append((score, task))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored]

def recommend_first_task(tasks, context):
    if not tasks:
        return None

    ranked = score_tasks(tasks, context)
    return ranked[0]

def generate_mini_plan(task):
    if not task:
        return []

    title = task["title"]

    return [
        "Pause and take one deep breath",
        f"Start with: {title}",
        "Work on it for 20 to 25 minutes",
        "Take a 5 minute break",
        "Then decide whether to continue or switch to the next task"
    ]

def generate_supportive_message(name, mood):
    if mood in ["overwhelmed", "stressed"]:
        return f"{name}, it’s okay. I know everything feels like a lot right now, but let’s sort it out together."

    if mood in ["tired"]:
        return f"{name}, you sound really low on energy right now. Let’s focus on just one manageable next step."

    if mood in ["confused"]:
        return f"{name}, it’s okay to feel unsure. We’ll break this down calmly."

    return f"{name}, let’s take this one step at a time and figure out the best next move."