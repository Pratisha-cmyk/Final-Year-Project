import re


def normalize(text):
    return re.sub(r"\s+", " ", text.strip())


def detect_mood_context(text):
    t = text.lower()

    return {
        "confused": any(x in t for x in ["confused", "don't know", "dont know", "unsure", "lost"]),
        "tired": any(x in t for x in ["tired", "sleepy", "no energy", "lazy", "exhausted", "lethargic"]),
        "overwhelmed": any(x in t for x in ["overwhelmed", "too much", "stressed", "pressure"]),
    }


def extract_candidate_tasks(text):
    original = normalize(text)
    lower = original.lower()

    tasks = []

    patterns = [
        r"(?:i need to|need to|have to)\s+([^,.!?]+)",
        r"(?:i also need to|also need to)\s+([^,.!?]+)",
        r"(?:i need)\s+([^,.!?]+)",
    ]

    chunks = []
    for pattern in patterns:
        chunks.extend(re.findall(pattern, lower))

    split_chunks = []
    for chunk in chunks:
        parts = re.split(r"\band\b|,", chunk)
        for part in parts:
            cleaned = part.strip(" .!?")
            if cleaned:
                split_chunks.append(cleaned)

    for part in split_chunks:
        part = part.strip()

        if "assignment" in part:
            title = "complete assignment"
        elif "report" in part:
            m = re.search(r"([a-z0-9\s]+report)", part)
            title = m.group(1).strip() if m else "complete report"
        elif "practice" in part and "dance" in part:
            title = "practice dance for spring carnival" if "spring carnival" in part else "practice dance"
        elif "study" in part or "test" in part or "exam" in part:
            title = "study for test"
        elif "workout" in part:
            title = "do home workout"
        elif "class" in part and "show" in part and "progress" in part:
            title = "prepare progress for class"
        elif "shower" in part:
            title = "take a shower"
        else:
            title = part

        if title not in tasks:
            tasks.append(title)

    return tasks


def build_supportive_opening(user_name, mood):
    parts = [f"{user_name}, it’s okay."]
    if mood["confused"]:
        parts.append("You sound really confused right now.")
    if mood["tired"]:
        parts.append("You also seem low on energy.")
    if mood["overwhelmed"]:
        parts.append("It sounds like a lot is piling up at once.")
    parts.append("Let’s figure this out step by step.")
    return " ".join(parts)


def build_followup_questions(tasks):
    questions = []

    for task in tasks:
        t = task.lower()

        if "assignment" in t:
            questions.append("When is your assignment due?")
        elif "report" in t:
            questions.append(f"When do you need to finish your {task}?")
        elif "dance" in t or "spring carnival" in t:
            questions.append("When is the spring carnival, or when do you need to be ready for it?")
        elif "test" in t or "exam" in t:
            questions.append("When is your test?")

    questions.append("Which task would cause the biggest problem if you delayed it?")
    questions.append("Which one do you have enough energy to start right now?")

    deduped = []
    for q in questions:
        if q not in deduped:
            deduped.append(q)

    return deduped[:5]


def analyze_and_recommend(text, user_name):
    mood = detect_mood_context(text)
    tasks = extract_candidate_tasks(text)

    opening = build_supportive_opening(user_name, mood)
    followup_questions = build_followup_questions(tasks)

    return {
        "message": opening,
        "tasks": tasks,
        "first_task": "",
        "needs_followup": True,
        "followup_questions": followup_questions
    }


def make_final_recommendation(original_text, answers_text, user_name):
    combined = f"{original_text}\n{answers_text}".lower()

    mood = detect_mood_context(original_text)
    tasks = extract_candidate_tasks(original_text)

    first_task = None
    reason = ""

    if any("assignment" in t for t in tasks):
        first_task = "complete assignment"
        reason = "Assignments are usually more urgent academically, and finishing even one part will reduce your stress."
    elif any("report" in t for t in tasks):
        first_task = "work on your report"
        reason = "The report sounds important and likely needs focused effort, so it is the safest thing to start first."
    elif any("test" in t for t in tasks):
        first_task = "study for test"
        reason = "Tests usually have strong academic impact, so starting revision early is the safer choice."
    elif any("dance" in t for t in tasks):
        first_task = "practice dance"
        reason = "Dance practice needs repetition over time, so starting earlier helps."
    elif tasks:
        first_task = tasks[0]
        reason = "This seems like the most important task mentioned right now."
    else:
        first_task = "the most urgent task"
        reason = "That sounds like the safest place to begin."

    after_task = "After that, you can rest a little, take a shower, or do a lighter task."

    if mood["tired"]:
        plan = [
            f"Start with {first_task} for 20 to 25 minutes",
            "Do only one focused block, not the whole thing",
            "Take a short break after that",
            after_task
        ]
    else:
        plan = [
            f"Start with {first_task}",
            "Work on it for 30 to 45 minutes",
            "Check your progress",
            after_task
        ]

    message = (
        f"{user_name}, based on what you told me, you should focus on {first_task} first. "
        f"{reason} {after_task}"
    )

    return {
        "message": message,
        "first_task": first_task,
        "reason": reason,
        "after_task": after_task,
        "plan": plan,
        "tasks": tasks
    }