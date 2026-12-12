from typing import Dict, List, Tuple

EVENT_QUESTIONS_BY_CATEGORY: Dict[str, List[Dict]] = {
    "Technology": [
        {
            "key": "preferred_track",
            "label": "Which symposium track interests you most?",
            "type": "select",
            "required": True,
            "options": [
                "Generative AI & LLMs",
                "Cloud & Kubernetes",
                "DevSecOps & CI/CD",
                "All Tracks",
            ],
        },
        {
            "key": "experience_level",
            "label": "Current experience level with Cloud / AI",
            "type": "select",
            "required": True,
            "options": ["Beginner", "Intermediate", "Advanced"],
        },
        {
            "key": "bringing_laptop",
            "label": "Will you bring a laptop for the live demo?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
        {
            "key": "speaker_topic",
            "label": "Any question or topic you want speakers to cover?",
            "type": "text",
            "required": False,
            "placeholder": "Optional — e.g., Kubernetes scaling or LLM deployment",
        },
    ],
    "Hackathon": [
        {
            "key": "team_name",
            "label": "Team Name (or enter 'Solo / Looking for Team')",
            "type": "text",
            "required": True,
            "placeholder": "e.g., CodeCrafters or Solo",
        },
        {
            "key": "team_role",
            "label": "Your primary role in the hackathon",
            "type": "select",
            "required": True,
            "options": [
                "Full-Stack Developer",
                "Frontend / UI-UX",
                "Backend / DevOps",
                "AI / ML Engineer",
            ],
        },
        {
            "key": "tech_stack",
            "label": "Preferred tech stack / tools",
            "type": "text",
            "required": True,
            "placeholder": "e.g., Python Flask, React, MySQL, Docker",
        },
        {
            "key": "overnight_meal",
            "label": "Meal & overnight accommodation preference",
            "type": "select",
            "required": True,
            "options": [
                "Vegetarian (Overnight Stay)",
                "Non-Vegetarian (Overnight Stay)",
                "Day Participant Only",
            ],
        },
    ],
    "Cultural": [
        {
            "key": "participation_type",
            "label": "How are you participating?",
            "type": "select",
            "required": True,
            "options": [
                "Audience / Attendee",
                "Music / Band Performance",
                "Dance Performance",
                "Drama / Theatre",
                "Art Showcase",
            ],
        },
        {
            "key": "group_name",
            "label": "Club / Group name (or 'Individual')",
            "type": "text",
            "required": True,
            "placeholder": "e.g., Campus Acoustic Club or Individual",
        },
        {
            "key": "session_slot",
            "label": "Preferred session slot",
            "type": "select",
            "required": True,
            "options": [
                "Evening Showcase (5 PM - 8 PM)",
                "Night Concert (8 PM - 10 PM)",
                "Full Festival Pass",
            ],
        },
    ],
    "Workshop": [
        {
            "key": "hardware_level",
            "label": "Prior Robotics / IoT experience",
            "type": "select",
            "required": True,
            "options": [
                "No prior experience",
                "Basic Arduino / ESP32",
                "Intermediate / Built bots before",
            ],
        },
        {
            "key": "preferred_kit",
            "label": "Preferred hands-on workshop kit",
            "type": "select",
            "required": True,
            "options": [
                "Autonomous Line-Following Bot",
                "ESP32 IoT Sensor Node",
                "Either Available Kit",
            ],
        },
        {
            "key": "lab_laptop",
            "label": "Will you bring your own laptop with IDE?",
            "type": "select",
            "required": True,
            "options": ["Yes, bringing my laptop", "No, need lab workstation"],
        },
    ],
    "Career": [
        {
            "key": "target_role",
            "label": "Target career role",
            "type": "select",
            "required": True,
            "options": [
                "Software Engineer (SDE)",
                "DevOps / Cloud Engineer",
                "Data / AI Analyst",
                "Product / Management",
            ],
        },
        {
            "key": "academic_year",
            "label": "Current academic year",
            "type": "select",
            "required": True,
            "options": ["2nd Year", "3rd Year", "Final Year", "Postgraduate"],
        },
        {
            "key": "resume_clinic",
            "label": "Sign up for 1-on-1 Resume Review / Mock Interview?",
            "type": "select",
            "required": True,
            "options": [
                "Yes — Resume Review & Mock Interview",
                "Resume Review Only",
                "Panel Q&A Session Only",
            ],
        },
    ],
    "Sports": [
        {
            "key": "sport_event",
            "label": "Select primary sport / competition",
            "type": "select",
            "required": True,
            "options": [
                "Track & Field Athletics",
                "3x3 Basketball",
                "Table Tennis",
                "4x100m Relay",
            ],
        },
        {
            "key": "entry_mode",
            "label": "Participation mode",
            "type": "select",
            "required": True,
            "options": ["Department Team", "Individual Entry", "Volunteer / Spectator"],
        },
        {
            "key": "jersey_size",
            "label": "Jersey / T-Shirt size",
            "type": "select",
            "required": True,
            "options": ["S", "M", "L", "XL"],
        },
        {
            "key": "fitness_confirm",
            "label": "Medical fitness confirmation",
            "type": "select",
            "required": True,
            "options": [
                "Yes, I confirm I am medically fit to participate",
                "Attending as Spectator / Volunteer only",
            ],
        },
    ],
}

DEFAULT_QUESTIONS: List[Dict] = [
    {
        "key": "interest_reason",
        "label": "Why would you like to attend this event?",
        "type": "text",
        "required": True,
        "placeholder": "Share your interest or goals for attending",
    },
    {
        "key": "experience_level",
        "label": "Familiarity with the event topic",
        "type": "select",
        "required": True,
        "options": ["Beginner", "Intermediate", "Advanced"],
    },
    {
        "key": "special_notes",
        "label": "Any special accommodations or notes?",
        "type": "text",
        "required": False,
        "placeholder": "Optional",
    },
]


def get_questions_for_event(event) -> List[Dict]:
    """Return the tailored registration questions for an event."""
    return EVENT_QUESTIONS_BY_CATEGORY.get(event.category, DEFAULT_QUESTIONS)


def validate_event_answers(event, form_data) -> Tuple[List[str], List[Dict[str, str]]]:
    """Validate submitted registration questionnaire answers for an event."""
    questions = get_questions_for_event(event)
    errors: List[str] = []
    responses: List[Dict[str, str]] = []

    for q in questions:
        field_name = f"q_{q['key']}"
        value = form_data.get(field_name, "").strip()

        if q.get("required") and not value:
            errors.append(f"Please answer: {q['label']}")
            continue

        if q.get("type") == "select" and value:
            allowed_options = q.get("options", [])
            if allowed_options and value not in allowed_options:
                errors.append(f"Invalid selection for: {q['label']}")
                continue

        if len(value) > 300:
            errors.append(f"Answer too long (max 300 chars) for: {q['label']}")
            continue

        if value:
            responses.append({"question": q["label"], "answer": value})

    return errors, responses
