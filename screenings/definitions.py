"""
Structured definitions for clinical screening tools.
Each screening defines its questions, the keywords that signal coverage,
and a coverage threshold (how many questions must be addressed to count as "screened").
"""

from dataclasses import dataclass, field


@dataclass
class ScreeningQuestion:
    id: str
    text: str
    # Keywords/phrases that indicate this question was addressed in the transcript
    coverage_signals: list[str]


@dataclass
class Screening:
    id: str
    name: str
    full_name: str
    description: str
    questions: list[ScreeningQuestion]
    # Minimum questions that must be covered to consider the screening done
    coverage_threshold: int = 1

    @property
    def question_count(self) -> int:
        return len(self.questions)


# ---------------------------------------------------------------------------
# PHQ-9 — Patient Health Questionnaire (Depression)
# ---------------------------------------------------------------------------
PHQ9 = Screening(
    id="PHQ-9",
    name="PHQ-9",
    full_name="Patient Health Questionnaire-9",
    description="9-item depression screening tool",
    coverage_threshold=3,
    questions=[
        ScreeningQuestion(
            id="PHQ9_Q1",
            text="Little interest or pleasure in doing things?",
            coverage_signals=[
                "interest", "pleasure", "enjoy", "hobbies", "activities",
                "things you used to do", "stopped doing"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q2",
            text="Feeling down, depressed, or hopeless?",
            coverage_signals=[
                "depressed", "depression", "down", "hopeless", "sad",
                "mood", "feeling low", "blue"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q3",
            text="Trouble falling or staying asleep, or sleeping too much?",
            coverage_signals=[
                "sleep", "insomnia", "trouble sleeping", "sleeping too much",
                "oversleeping", "staying asleep", "falling asleep", "rest"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q4",
            text="Feeling tired or having little energy?",
            coverage_signals=[
                "tired", "fatigue", "energy", "exhausted", "worn out",
                "no energy", "sluggish"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q5",
            text="Poor appetite or overeating?",
            coverage_signals=[
                "appetite", "eating", "food", "overeating", "not hungry",
                "weight", "diet"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q6",
            text="Feeling bad about yourself — or that you are a failure?",
            coverage_signals=[
                "failure", "worthless", "bad about yourself", "guilt",
                "self-esteem", "letting people down", "disappointed"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q7",
            text="Trouble concentrating on things?",
            coverage_signals=[
                "concentrate", "focus", "concentration", "distracted",
                "attention", "mind wandering"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q8",
            text="Moving or speaking slowly, or being fidgety/restless?",
            coverage_signals=[
                "slow", "restless", "fidgety", "moving slowly",
                "psychomotor", "agitated"
            ],
        ),
        ScreeningQuestion(
            id="PHQ9_Q9",
            text="Thoughts of being better off dead or hurting yourself?",
            coverage_signals=[
                "suicide", "suicidal", "self-harm", "hurt yourself",
                "better off dead", "end your life", "thoughts of death",
                "harm yourself", "si"
            ],
        ),
    ],
)

# ---------------------------------------------------------------------------
# AUDIT-C — Alcohol Use Disorders Identification Test (Consumption)
# ---------------------------------------------------------------------------
AUDIT_C = Screening(
    id="AUDIT-C",
    name="AUDIT-C",
    full_name="Alcohol Use Disorders Identification Test - Consumption",
    description="3-item alcohol use screening",
    coverage_threshold=2,
    questions=[
        ScreeningQuestion(
            id="AUDIT_Q1",
            text="How often do you have a drink containing alcohol?",
            coverage_signals=[
                "drink", "alcohol", "drinking", "how often", "beer",
                "wine", "liquor", "spirits", "drinks per week"
            ],
        ),
        ScreeningQuestion(
            id="AUDIT_Q2",
            text="How many drinks do you have on a typical day when you are drinking?",
            coverage_signals=[
                "how many drinks", "typical day", "drinks a day",
                "drinks per day", "number of drinks", "standard drink"
            ],
        ),
        ScreeningQuestion(
            id="AUDIT_Q3",
            text="How often do you have 6 or more drinks on one occasion?",
            coverage_signals=[
                "binge", "six drinks", "6 drinks", "heavy drinking",
                "one occasion", "binge drink", "heavily"
            ],
        ),
    ],
)

# ---------------------------------------------------------------------------
# GAD-7 — Generalized Anxiety Disorder Scale
# ---------------------------------------------------------------------------
GAD7 = Screening(
    id="GAD-7",
    name="GAD-7",
    full_name="Generalized Anxiety Disorder 7-item Scale",
    description="7-item anxiety screening tool",
    coverage_threshold=2,
    questions=[
        ScreeningQuestion(
            id="GAD7_Q1",
            text="Feeling nervous, anxious, or on edge?",
            coverage_signals=[
                "anxious", "anxiety", "nervous", "on edge", "worried",
                "worry", "tense", "uneasy"
            ],
        ),
        ScreeningQuestion(
            id="GAD7_Q2",
            text="Not being able to stop or control worrying?",
            coverage_signals=[
                "can't stop worrying", "control worry", "excessive worry",
                "constant worry", "stop worrying"
            ],
        ),
        ScreeningQuestion(
            id="GAD7_Q3",
            text="Worrying too much about different things?",
            coverage_signals=[
                "worry about everything", "too much worry",
                "different things", "multiple worries"
            ],
        ),
        ScreeningQuestion(
            id="GAD7_Q4",
            text="Trouble relaxing?",
            coverage_signals=[
                "relax", "relaxation", "can't relax", "unwind",
                "calm down", "tension"
            ],
        ),
        ScreeningQuestion(
            id="GAD7_Q5",
            text="Being so restless that it is hard to sit still?",
            coverage_signals=[
                "restless", "sit still", "can't sit", "fidget", "pacing"
            ],
        ),
        ScreeningQuestion(
            id="GAD7_Q6",
            text="Becoming easily annoyed or irritable?",
            coverage_signals=[
                "irritable", "irritability", "annoyed", "angry",
                "short-tempered", "snap", "temper"
            ],
        ),
        ScreeningQuestion(
            id="GAD7_Q7",
            text="Feeling afraid as if something awful might happen?",
            coverage_signals=[
                "afraid", "fear", "dread", "something awful",
                "panic", "doom", "scared"
            ],
        ),
    ],
)

# ---------------------------------------------------------------------------
# CAGE — Substance Use Screening
# ---------------------------------------------------------------------------
CAGE = Screening(
    id="CAGE",
    name="CAGE",
    full_name="CAGE Questionnaire",
    description="4-item substance use screening (Cut down, Annoyed, Guilty, Eye-opener)",
    coverage_threshold=2,
    questions=[
        ScreeningQuestion(
            id="CAGE_Q1",
            text="Have you ever felt you should Cut down on your drinking?",
            coverage_signals=[
                "cut down", "cutting back", "drink less", "reduce drinking",
                "stop drinking", "quit drinking"
            ],
        ),
        ScreeningQuestion(
            id="CAGE_Q2",
            text="Have people Annoyed you by criticizing your drinking?",
            coverage_signals=[
                "annoyed", "criticized", "people say", "family worried",
                "concerned about drinking", "others noticed"
            ],
        ),
        ScreeningQuestion(
            id="CAGE_Q3",
            text="Have you ever felt bad or Guilty about your drinking?",
            coverage_signals=[
                "guilty", "guilt", "bad about drinking", "regret",
                "ashamed", "shame", "embarrassed"
            ],
        ),
        ScreeningQuestion(
            id="CAGE_Q4",
            text="Have you ever had a drink first thing in the morning (Eye-opener)?",
            coverage_signals=[
                "morning drink", "eye opener", "first thing",
                "wake up and drink", "drink in the morning", "hangover cure"
            ],
        ),
    ],
)

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
ALL_SCREENINGS: dict[str, Screening] = {
    s.id: s for s in [PHQ9, AUDIT_C, GAD7, CAGE]
}
