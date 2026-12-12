from typing import Dict, List, Tuple

EVENT_ELIGIBILITY_CRITERIA: Dict[str, List[str]] = {
    "Technology": [
        "Basic programming knowledge (Python, Java, or C++) is required.",
        "Must commit to attending the full 4-hour symposium in person.",
    ],
    "Hackathon": [
        "Prior experience building at least one coding/software project is required.",
        "Must be available for the full 24-hour event with a valid College ID.",
    ],
    "Cultural": [
        "Must be a currently enrolled student with a valid College ID.",
        "Stage performers (Music/Dance/Drama) must have completed club auditions or coordinator approval.",
    ],
    "Workshop": [
        "Basic electronics or C programming coursework familiarity is required.",
        "Must agree to hardware lab safety & component handling guidelines.",
    ],
    "Career": [
        "Open exclusively to 3rd Year, Final Year, and Postgraduate students.",
        "Requires an updated resume and minimum 6.0 CGPA (no active backlogs).",
    ],
    "Sports": [
        "Active athletes must confirm medical fitness for physical sports.",
        "Active athletes must bring proper sports shoes and college sports kit.",
    ],
}

DEFAULT_ELIGIBILITY_CRITERIA: List[str] = [
    "Must carry a valid College ID and meet the session prerequisites.",
]

EVENT_QUESTIONS_BY_CATEGORY: Dict[str, List[Dict]] = {
    "Technology": [
        {
            "key": "basic_programming",
            "label": "Do you have basic programming knowledge (Python, Java, or C++)?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
        {
            "key": "full_attendance",
            "label": "Can you attend the full 4-hour symposium in person?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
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
            "key": "prior_project",
            "label": "Have you built at least one coding or software project before?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
        {
            "key": "full_24h_commit",
            "label": "Can you stay for the full 24-hour hackathon with a valid College ID?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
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
            "key": "valid_college_id",
            "label": "Are you a currently enrolled student with a valid College ID?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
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
            "key": "audition_status",
            "label": "If performing on stage, have you cleared club auditions / coordinator approval?",
            "type": "select",
            "required": True,
            "options": [
                "Yes - Approved / Auditioned",
                "Attending as Audience Only",
                "No - Not auditioned yet",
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
            "key": "electronics_prereq",
            "label": "Have you completed basic electronics or C programming coursework?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
        {
            "key": "lab_safety",
            "label": "Do you agree to follow hardware lab safety & component handling guidelines?",
            "type": "select",
            "required": True,
            "options": ["Yes, I agree", "No"],
        },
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
            "key": "academic_year",
            "label": "Current academic year (Eligibility: 3rd Year, Final Year, or PG)",
            "type": "select",
            "required": True,
            "options": ["1st Year", "2nd Year", "3rd Year", "Final Year", "Postgraduate"],
        },
        {
            "key": "cgpa_resume_ready",
            "label": "Do you have an updated resume and minimum 6.0 CGPA with no active backlogs?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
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
            "key": "entry_mode",
            "label": "Participation mode",
            "type": "select",
            "required": True,
            "options": ["Department Team", "Individual Entry", "Volunteer / Spectator"],
        },
        {
            "key": "fitness_confirm",
            "label": "Medical fitness confirmation",
            "type": "select",
            "required": True,
            "options": [
                "Yes, I confirm I am medically fit to participate",
                "Attending as Spectator / Volunteer only",
                "No - Medical restriction",
            ],
        },
        {
            "key": "sports_kit",
            "label": "Will you bring proper sports shoes and college sports kit?",
            "type": "select",
            "required": True,
            "options": ["Yes", "No"],
        },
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
            "key": "jersey_size",
            "label": "Jersey / T-Shirt size",
            "type": "select",
            "required": True,
            "options": ["S", "M", "L", "XL"],
        },
    ],
}

DEFAULT_QUESTIONS: List[Dict] = [
    {
        "key": "valid_college_id",
        "label": "Do you meet the event prerequisites and carry a valid College ID?",
        "type": "select",
        "required": True,
        "options": ["Yes", "No"],
    },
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
]


def get_questions_for_event(event) -> List[Dict]:
    """Return the tailored registration questions for an event."""
    return EVENT_QUESTIONS_BY_CATEGORY.get(event.category, DEFAULT_QUESTIONS)


def get_eligibility_summary(event) -> List[str]:
    """Return human-readable eligibility criteria for an event."""
    return EVENT_ELIGIBILITY_CRITERIA.get(event.category, DEFAULT_ELIGIBILITY_CRITERIA)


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


def check_event_eligibility(event, form_data) -> Tuple[bool, List[str]]:
    """Evaluate whether the student is eligible for the given event."""
    reasons: List[str] = []
    category = event.category

    def ans(key: str) -> str:
        return form_data.get(f"q_{key}", "").strip()

    if category == "Technology":
        if ans("basic_programming") != "Yes":
            reasons.append("Basic programming knowledge (Python, Java, or C++) is required for hands-on sessions.")
        if ans("full_attendance") != "Yes":
            reasons.append("Participants must commit to attending the full 4-hour symposium in person.")

    elif category == "Hackathon":
        if ans("prior_project") != "Yes":
            reasons.append("At least one prior coding/software project is required to enter the 24H Hackathon.")
        if ans("full_24h_commit") != "Yes":
            reasons.append("Participants must be available for the full 24-hour hackathon with a College ID.")

    elif category == "Cultural":
        if ans("valid_college_id") != "Yes":
            reasons.append("Only currently enrolled students with a valid College ID may register.")
        if ans("participation_type") != "Audience / Attendee" and ans("audition_status") != "Yes - Approved / Auditioned":
            reasons.append("Stage performers must clear club auditions/coordinator approval first (or select Audience / Attendee).")

    elif category == "Workshop":
        if ans("electronics_prereq") != "Yes":
            reasons.append("Basic electronics or C programming familiarity is required before using lab kits.")
        if ans("lab_safety") != "Yes, I agree":
            reasons.append("You must agree to the hardware lab safety and component handling guidelines.")

    elif category == "Career":
        if ans("academic_year") not in {"3rd Year", "Final Year", "Postgraduate"}:
            reasons.append("Campus Placement & Career Summit is restricted to 3rd Year, Final Year, and Postgraduate students.")
        if ans("cgpa_resume_ready") != "Yes":
            reasons.append("An updated resume and minimum 6.0 CGPA (no active backlogs) are required.")

    elif category == "Sports":
        if ans("entry_mode") != "Volunteer / Spectator":
            if ans("fitness_confirm") != "Yes, I confirm I am medically fit to participate":
                reasons.append("Active sports participants must confirm medical fitness (or register as Volunteer / Spectator).")
            if ans("sports_kit") != "Yes":
                reasons.append("Proper sports shoes and college sports kit are mandatory for active competitors.")

    else:
        if ans("valid_college_id") != "Yes":
            reasons.append("You must meet the event prerequisites and carry a valid College ID.")

    return len(reasons) == 0, reasons
