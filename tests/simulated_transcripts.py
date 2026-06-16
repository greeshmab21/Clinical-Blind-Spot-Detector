"""
50 simulated clinical visit transcripts for blind-spot detection testing.

Each transcript is tagged with:
  - covered: set of screening IDs addressed in the visit
  - missed:  set of screening IDs NOT addressed (expected blind spots)

Transcripts span a range of specialties and clinical scenarios to stress-test
the detector's robustness.
"""

from dataclasses import dataclass


@dataclass
class SimulatedTranscript:
    id: str
    scenario: str
    transcript: str
    covered: set[str]       # screening IDs the visit addresses
    missed: set[str]        # screening IDs that are blind spots


TRANSCRIPTS: list[SimulatedTranscript] = [
    # ------------------------------------------------------------------
    # 1-5: Annual wellness — varying completeness
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T01",
        scenario="Annual wellness — full screening",
        transcript=(
            "Doctor: How have you been feeling emotionally? Any depression or feeling down? "
            "Patient: Sometimes I feel low, not really enjoying things I used to. "
            "Doctor: On a scale, how often? Let's go through the PHQ-9 — feeling tired, trouble sleeping? "
            "Patient: Yes both actually. "
            "Doctor: Appetite changes, concentration issues? "
            "Patient: My appetite has been poor. "
            "Doctor: Any thoughts of harming yourself? "
            "Patient: No. "
            "Doctor: Now about alcohol — how often do you drink? "
            "Patient: About twice a week. "
            "Doctor: How many drinks on a typical day? "
            "Patient: Maybe two or three. "
            "Doctor: Ever have six or more on one occasion? "
            "Patient: Rarely. "
            "Doctor: Any anxiety — feeling nervous or on edge? "
            "Patient: Yes, quite a bit lately. "
            "Doctor: Trouble relaxing or worrying too much? "
            "Patient: Yes, worrying constantly."
        ),
        covered={"PHQ-9", "AUDIT-C", "GAD-7"},
        missed={"CAGE"},
    ),
    SimulatedTranscript(
        id="T02",
        scenario="Annual wellness — depression only",
        transcript=(
            "Doctor: How's your mood been? Feeling depressed or hopeless? "
            "Patient: A bit hopeless lately. "
            "Doctor: Trouble sleeping? "
            "Patient: Yes, insomnia. "
            "Doctor: Little interest in things? "
            "Patient: I've lost interest in my hobbies. "
            "Doctor: Any suicidal thoughts? "
            "Patient: No. "
            "Doctor: Good. Let's check your blood pressure."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T03",
        scenario="Annual wellness — alcohol focus",
        transcript=(
            "Doctor: Tell me about your alcohol use. How often do you drink? "
            "Patient: About four days a week. "
            "Doctor: How many drinks per day? "
            "Patient: Three usually. "
            "Doctor: Have you ever had six or more drinks at once? "
            "Patient: Yes, on weekends sometimes. "
            "Doctor: Have you felt you should cut down? "
            "Patient: My wife thinks so. "
            "Doctor: Has that annoyed you — her criticizing your drinking? "
            "Patient: A little. "
            "Doctor: Blood work looks fine otherwise."
        ),
        covered={"AUDIT-C", "CAGE"},
        missed={"PHQ-9", "GAD-7"},
    ),
    SimulatedTranscript(
        id="T04",
        scenario="Annual wellness — anxiety and depression",
        transcript=(
            "Doctor: Any feelings of anxiety? "
            "Patient: Very anxious, can't stop worrying. "
            "Doctor: Trouble relaxing? "
            "Patient: Never. "
            "Doctor: Feeling afraid something bad will happen? "
            "Patient: All the time. "
            "Doctor: Mood — depressed or down? "
            "Patient: Yes, feeling hopeless. "
            "Doctor: Losing interest in things? "
            "Patient: Completely. "
            "Doctor: Suicidal thoughts? "
            "Patient: No."
        ),
        covered={"PHQ-9", "GAD-7"},
        missed={"AUDIT-C", "CAGE"},
    ),
    SimulatedTranscript(
        id="T05",
        scenario="Annual wellness — nothing screened",
        transcript=(
            "Doctor: Blood pressure looks good. Weight is stable. "
            "Any new medications? "
            "Patient: No. "
            "Doctor: Vaccines are up to date. See you next year."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),

    # ------------------------------------------------------------------
    # 6-10: Primary care follow-up
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T06",
        scenario="Diabetes follow-up — PHQ-9 incidentally addressed",
        transcript=(
            "Doctor: A1C is 7.2, improvement. How's your energy? "
            "Patient: Tired all the time. "
            "Doctor: Sleep okay? "
            "Patient: Not great, trouble falling asleep. "
            "Doctor: Are you feeling depressed or hopeless? "
            "Patient: A little hopeless about managing this. "
            "Doctor: Appetite? "
            "Patient: Poor. "
            "Doctor: Adjust metformin dose and recheck in 3 months."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T07",
        scenario="Hypertension follow-up — alcohol discussed",
        transcript=(
            "Doctor: BP is 148/92 — still elevated. Do you drink alcohol? "
            "Patient: Yes, about a drink a day. "
            "Doctor: How often per week? "
            "Patient: Five or six days. "
            "Doctor: Number of drinks on a typical drinking day? "
            "Patient: One or two. "
            "Doctor: Ever binge — six or more? "
            "Patient: No. "
            "Doctor: We'll increase your lisinopril."
        ),
        covered={"AUDIT-C"},
        missed={"PHQ-9", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T08",
        scenario="Follow-up fatigue — full behavioral screen",
        transcript=(
            "Doctor: You came in for fatigue. Tell me more. "
            "Patient: Just exhausted, no energy. "
            "Doctor: Mood — are you depressed? "
            "Patient: Yes. "
            "Doctor: Little interest in things? "
            "Patient: Yes. "
            "Doctor: Thoughts of suicide? "
            "Patient: No. "
            "Doctor: Do you drink? How often? "
            "Patient: Weekends, two or three drinks. "
            "Doctor: Any binge drinking? "
            "Patient: No. "
            "Doctor: Anxiety? Worrying excessively? "
            "Patient: Not really. "
            "Doctor: Have you ever felt you should cut down on drinking? "
            "Patient: No. "
            "Doctor: Anyone criticized your drinking? "
            "Patient: No."
        ),
        covered={"PHQ-9", "AUDIT-C", "CAGE"},
        missed={"GAD-7"},
    ),
    SimulatedTranscript(
        id="T09",
        scenario="Follow-up insomnia — sleep-focused, misses mood screen",
        transcript=(
            "Doctor: How's the sleep? "
            "Patient: Still terrible, maybe four hours a night. "
            "Doctor: Trouble falling asleep or staying asleep? "
            "Patient: Both. "
            "Doctor: Let's try trazodone. Avoid alcohol near bedtime. "
            "Patient: I don't drink much. "
            "Doctor: Good. Check in two weeks."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T10",
        scenario="Follow-up — patient volunteers anxiety symptoms",
        transcript=(
            "Doctor: How are you doing today? "
            "Patient: Really anxious, nervous all the time. "
            "Doctor: Can you stop worrying? "
            "Patient: No, it's constant. "
            "Doctor: Feeling irritable? "
            "Patient: Yes. "
            "Doctor: Afraid something bad will happen? "
            "Patient: Every day. "
            "Doctor: That sounds like anxiety. We'll do a GAD-7 form. Let me check labs."
        ),
        covered={"GAD-7"},
        missed={"PHQ-9", "AUDIT-C", "CAGE"},
    ),

    # ------------------------------------------------------------------
    # 11-15: Mental health encounters
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T11",
        scenario="Psych intake — comprehensive",
        transcript=(
            "Therapist: Tell me how you've been feeling. "
            "Patient: Really depressed, hopeless. I've lost interest in everything. "
            "Therapist: How's your sleep? Appetite? "
            "Patient: Terrible sleep, no appetite. "
            "Therapist: Concentration? "
            "Patient: Can't focus at all. "
            "Therapist: Any thoughts of suicide or self-harm? "
            "Patient: Sometimes. "
            "Therapist: I want to ask about alcohol — how often do you drink? "
            "Patient: Daily. "
            "Therapist: How many? "
            "Patient: Four or five. "
            "Therapist: Six or more? "
            "Patient: Yes on weekends. "
            "Therapist: Have you felt you need to cut down? "
            "Patient: Yes. "
            "Therapist: Guilt about drinking? "
            "Patient: A lot. "
            "Therapist: Morning drinks? "
            "Patient: Sometimes. "
            "Therapist: Anxiety — nervous, worrying? "
            "Patient: Very. Can't relax. "
            "Therapist: Afraid of something happening? "
            "Patient: Yes."
        ),
        covered={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
        missed=set(),
    ),
    SimulatedTranscript(
        id="T12",
        scenario="Depression follow-up — CAGE missed",
        transcript=(
            "Therapist: PHQ-9 score is 14 today, improvement from 18. "
            "Patient: I do feel a bit better. Still tired and some trouble sleeping. "
            "Therapist: Still feeling hopeless? "
            "Patient: Less so. "
            "Therapist: Suicidal thoughts? "
            "Patient: No. "
            "Therapist: Great. Continue escitalopram 20mg."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T13",
        scenario="Anxiety follow-up — depression partially addressed",
        transcript=(
            "Doctor: How's the anxiety? "
            "Patient: Better but still worried all the time. "
            "Doctor: Trouble relaxing? "
            "Patient: Yes. "
            "Doctor: Feeling afraid? "
            "Patient: Less so. "
            "Doctor: Mood okay? "
            "Patient: A bit down. "
            "Doctor: Losing interest in things? "
            "Patient: Somewhat."
        ),
        covered={"GAD-7", "PHQ-9"},
        missed={"AUDIT-C", "CAGE"},
    ),
    SimulatedTranscript(
        id="T14",
        scenario="Crisis visit — SI focus, alcohol missed",
        transcript=(
            "Doctor: I understand you had thoughts of ending your life. "
            "Patient: Yes, I've been thinking about it. "
            "Doctor: Do you have a plan? "
            "Patient: Not really. "
            "Doctor: Are you feeling depressed? "
            "Patient: Very. "
            "Doctor: Hopeless? "
            "Patient: Completely. "
            "Doctor: We're going to keep you safe. I'm referring you to psychiatry."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T15",
        scenario="Behavioral health — substance focus",
        transcript=(
            "Counselor: Tell me about your drinking. How often? "
            "Patient: Every day. "
            "Counselor: Have you tried to cut down? "
            "Patient: Many times. "
            "Counselor: Do people criticize your drinking? "
            "Patient: My family constantly. "
            "Counselor: Feel guilty? "
            "Patient: Yes. "
            "Counselor: Morning drink to steady yourself? "
            "Patient: Yes."
        ),
        covered={"CAGE"},
        missed={"PHQ-9", "AUDIT-C", "GAD-7"},
    ),

    # ------------------------------------------------------------------
    # 16-20: Urgent care / ED
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T16",
        scenario="ED visit chest pain — nothing behavioral screened",
        transcript=(
            "Nurse: When did the chest pain start? "
            "Patient: This morning, sharp pain. "
            "Nurse: Rate it 1-10? "
            "Patient: Seven. "
            "Doctor: EKG looks normal. Let's run troponin. "
            "Patient: Okay. "
            "Doctor: You're likely having musculoskeletal pain. Take ibuprofen."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T17",
        scenario="ED visit alcohol intoxication — AUDIT-C and CAGE covered",
        transcript=(
            "Doctor: You came in intoxicated. How often do you drink? "
            "Patient: Every day. "
            "Doctor: How many drinks? "
            "Patient: Maybe ten. "
            "Doctor: Have you had six or more in one sitting? "
            "Patient: Always. "
            "Doctor: Have you tried to cut down? "
            "Patient: I want to stop. "
            "Doctor: Felt guilty? "
            "Patient: Yes. "
            "Doctor: Morning drink? "
            "Patient: Yes to function."
        ),
        covered={"AUDIT-C", "CAGE"},
        missed={"PHQ-9", "GAD-7"},
    ),
    SimulatedTranscript(
        id="T18",
        scenario="Urgent care — URI, nothing behavioral",
        transcript=(
            "Doctor: Sounds like a sinus infection. How long have you had the congestion? "
            "Patient: About a week. "
            "Doctor: Fever? "
            "Patient: 99.5 yesterday. "
            "Doctor: I'll prescribe amoxicillin. Rest and fluids."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T19",
        scenario="ED — panic attack, anxiety screened",
        transcript=(
            "Doctor: Sounds like a panic attack. Are you very anxious usually? "
            "Patient: Terribly anxious, feel like something awful will happen. "
            "Doctor: Trouble relaxing? "
            "Patient: Can't relax. "
            "Doctor: Worrying all the time? "
            "Patient: Constantly. "
            "Doctor: Heart and lungs are clear."
        ),
        covered={"GAD-7"},
        missed={"PHQ-9", "AUDIT-C", "CAGE"},
    ),
    SimulatedTranscript(
        id="T20",
        scenario="ED — overdose, comprehensive screening",
        transcript=(
            "Doctor: You overdosed on your own medication? "
            "Patient: I wanted to die. "
            "Doctor: Are you depressed? Hopeless? "
            "Patient: Completely hopeless. "
            "Doctor: Suicidal thoughts before tonight? "
            "Patient: For weeks. "
            "Doctor: Alcohol use — how much do you drink? "
            "Patient: A bottle of wine every night. "
            "Doctor: How many drinks is that? "
            "Patient: About five. "
            "Doctor: Felt guilty about drinking? "
            "Patient: Yes. "
            "Doctor: Morning drink? "
            "Patient: Yes. "
            "Doctor: Anxiety — worrying excessively? "
            "Patient: Always. "
            "Doctor: Trouble relaxing? "
            "Patient: Never can relax."
        ),
        covered={"PHQ-9", "AUDIT-C", "CAGE", "GAD-7"},
        missed=set(),
    ),

    # ------------------------------------------------------------------
    # 21-30: Specialty clinics
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T21",
        scenario="Cardiology — risk factors, behavioral missed",
        transcript=(
            "Cardiologist: Stress test was negative. Your lipids are controlled. "
            "Patient: Good news. "
            "Cardiologist: Any chest pain or shortness of breath? "
            "Patient: Some exertional dyspnea. "
            "Cardiologist: Increase your walking program."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T22",
        scenario="GI — IBS, stress link, anxiety partially surfaced",
        transcript=(
            "GI: IBS often worsened by stress. Are you anxious? "
            "Patient: Very anxious and can't stop worrying. "
            "GI: That could be aggravating your gut. Do you drink alcohol? "
            "Patient: A couple glasses of wine daily. "
            "GI: How many on a typical day? "
            "Patient: Two usually."
        ),
        covered={"GAD-7", "AUDIT-C"},
        missed={"PHQ-9", "CAGE"},
    ),
    SimulatedTranscript(
        id="T23",
        scenario="OB — postpartum visit, PHQ-9 screened",
        transcript=(
            "OB: How are you feeling since delivery? "
            "Patient: Pretty down, not enjoying being with my baby. "
            "OB: Are you depressed? "
            "Patient: I think so. "
            "OB: Trouble sleeping? "
            "Patient: Beyond normal baby sleep. "
            "OB: Thoughts of hurting yourself or your baby? "
            "Patient: No. "
            "OB: Appetite? "
            "Patient: Not eating much."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T24",
        scenario="Oncology — cancer diagnosis, PHQ-9 partial",
        transcript=(
            "Oncologist: The biopsy confirmed stage 2 breast cancer. "
            "Patient: I feel hopeless. "
            "Oncologist: That's understandable. Are you depressed? "
            "Patient: Yes. "
            "Oncologist: We'll have our social worker follow up. "
            "Patient: Thank you."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T25",
        scenario="Orthopedics — knee replacement, nothing behavioral",
        transcript=(
            "Ortho: X-ray shows severe arthritis. We should discuss knee replacement. "
            "Patient: How long is recovery? "
            "Ortho: About six weeks. Physical therapy after. "
            "Patient: Okay, let's do it."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T26",
        scenario="Neurology — migraine, stress and alcohol mentioned",
        transcript=(
            "Neurologist: Migraines are often triggered by stress and alcohol. "
            "How often do you drink? "
            "Patient: A few times a week. "
            "Neurologist: How many drinks? "
            "Patient: Two or three. "
            "Neurologist: Any binge drinking? "
            "Patient: No. "
            "Neurologist: Are you anxious or under stress? "
            "Patient: Very stressed and worrying constantly. "
            "Neurologist: Can you relax? "
            "Patient: Not easily."
        ),
        covered={"AUDIT-C", "GAD-7"},
        missed={"PHQ-9", "CAGE"},
    ),
    SimulatedTranscript(
        id="T27",
        scenario="Sleep clinic — insomnia, PHQ-9 explored",
        transcript=(
            "Sleep doctor: Tell me about your insomnia. "
            "Patient: Can't fall or stay asleep. "
            "Sleep doctor: Are you depressed? "
            "Patient: Somewhat. Lost interest in hobbies. "
            "Sleep doctor: Tired all day? "
            "Patient: Exhausted. "
            "Sleep doctor: Anxiety at night? Worrying? "
            "Patient: Racing thoughts."
        ),
        covered={"PHQ-9", "GAD-7"},
        missed={"AUDIT-C", "CAGE"},
    ),
    SimulatedTranscript(
        id="T28",
        scenario="Endocrinology — thyroid, mood discussed",
        transcript=(
            "Endo: Hypothyroidism can cause fatigue and depression. "
            "How's your mood? "
            "Patient: Depressed and no energy. "
            "Endo: Losing interest in things? "
            "Patient: Yes. "
            "Endo: TSH is 8.5, we'll increase levothyroxine."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T29",
        scenario="Rheumatology — lupus, comprehensive behavioral",
        transcript=(
            "Rheumatologist: Lupus patients often have mental health challenges. "
            "Are you depressed? Hopeless? "
            "Patient: Yes, very depressed. "
            "Doctor: Suicidal thoughts? "
            "Patient: No. "
            "Doctor: Anxiety? "
            "Patient: Very anxious, nervous all the time. "
            "Doctor: Drinking? How often? "
            "Patient: Daily. "
            "Doctor: How many? "
            "Patient: Three or four. "
            "Doctor: Tried to cut down? "
            "Patient: Yes but failed."
        ),
        covered={"PHQ-9", "GAD-7", "AUDIT-C", "CAGE"},
        missed=set(),
    ),
    SimulatedTranscript(
        id="T30",
        scenario="Dermatology — acne, nothing behavioral",
        transcript=(
            "Derm: Your acne is moderate. Let's try tretinoin cream. "
            "Patient: Will it clear up? "
            "Derm: Takes three months. Wear SPF 30."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),

    # ------------------------------------------------------------------
    # 31-40: Diverse patient scenarios
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T31",
        scenario="Elderly patient — PHQ-9 and AUDIT-C",
        transcript=(
            "Doctor: At your age depression is common. Feeling down or hopeless? "
            "Patient: Very hopeless. Not sleeping. "
            "Doctor: Loss of interest? "
            "Patient: Don't enjoy anything anymore. "
            "Doctor: Appetite? "
            "Patient: Not eating much. "
            "Doctor: Do you drink? "
            "Patient: A little wine each evening. "
            "Doctor: How often? "
            "Patient: Every night. "
            "Doctor: How many glasses? "
            "Patient: Two."
        ),
        covered={"PHQ-9", "AUDIT-C"},
        missed={"GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T32",
        scenario="College student — anxiety and alcohol",
        transcript=(
            "Doctor: College is stressful. Any anxiety? "
            "Patient: Extremely anxious. Can't stop worrying about grades. "
            "Doctor: Trouble relaxing? "
            "Patient: Never. "
            "Doctor: Feeling afraid? "
            "Patient: Always. "
            "Doctor: Drinking at college? How often? "
            "Patient: Weekends mostly. "
            "Doctor: How many drinks? "
            "Patient: Six or more at parties."
        ),
        covered={"GAD-7", "AUDIT-C"},
        missed={"PHQ-9", "CAGE"},
    ),
    SimulatedTranscript(
        id="T33",
        scenario="Veteran — PTSD symptoms, partial screen",
        transcript=(
            "VA doctor: How have you been since discharge? "
            "Patient: Nightmares, hypervigilant, very anxious. "
            "Doctor: Feeling nervous or on edge constantly? "
            "Patient: Always. "
            "Doctor: Afraid something bad will happen? "
            "Patient: Yes. "
            "Doctor: Drinking to cope? How much? "
            "Patient: Quite a bit. Daily. "
            "Doctor: How many per day? "
            "Patient: Six to eight."
        ),
        covered={"GAD-7", "AUDIT-C"},
        missed={"PHQ-9", "CAGE"},
    ),
    SimulatedTranscript(
        id="T34",
        scenario="Postpartum — mood and substance",
        transcript=(
            "OB: How are you emotionally postpartum? "
            "Patient: Sad, crying a lot, hopeless. "
            "OB: Lost interest in being with your baby? "
            "Patient: Yes. "
            "OB: Thoughts of harm to yourself or the baby? "
            "Patient: No. "
            "OB: Are you drinking at all? "
            "Patient: A glass or two of wine to unwind. "
            "OB: How often per week? "
            "Patient: Most nights. "
            "OB: Six or more? "
            "Patient: No."
        ),
        covered={"PHQ-9", "AUDIT-C"},
        missed={"GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T35",
        scenario="Chronic pain patient — depression and substance",
        transcript=(
            "Doctor: Chronic pain really affects mood. Are you depressed? "
            "Patient: Severely. "
            "Doctor: Hopeless about the pain ever improving? "
            "Patient: Completely. "
            "Doctor: Suicidal thoughts? "
            "Patient: I think about it sometimes. "
            "Doctor: Do you drink to manage the pain? "
            "Patient: A lot. Five or six drinks a day. "
            "Doctor: Have you tried to cut down? "
            "Patient: Yes. "
            "Doctor: Guilty about it? "
            "Patient: Very."
        ),
        covered={"PHQ-9", "AUDIT-C", "CAGE"},
        missed={"GAD-7"},
    ),
    SimulatedTranscript(
        id="T36",
        scenario="Adolescent — depression screening only",
        transcript=(
            "Pediatrician: How are you feeling at school and at home? "
            "Patient: Pretty sad. I don't want to do anything anymore. "
            "Doctor: Trouble sleeping? "
            "Patient: Yes. "
            "Doctor: Feeling hopeless? "
            "Patient: Yes. "
            "Doctor: Any thoughts of hurting yourself? "
            "Patient: No."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T37",
        scenario="Immigrant patient — all screenings addressed",
        transcript=(
            "Doctor: How are you adjusting? Feeling anxious or worried? "
            "Patient: Very anxious, can't stop worrying about family. "
            "Doctor: Trouble relaxing? "
            "Patient: Yes. "
            "Doctor: Depressed? "
            "Patient: Yes, hopeless about the future. "
            "Doctor: Suicidal thoughts? "
            "Patient: No. "
            "Doctor: Do you drink? "
            "Patient: Sometimes. "
            "Doctor: How often and how many drinks? "
            "Patient: Twice a week, one or two. "
            "Doctor: Ever drink a lot at once? "
            "Patient: No. "
            "Doctor: Have you felt you should cut down? "
            "Patient: No."
        ),
        covered={"PHQ-9", "GAD-7", "AUDIT-C", "CAGE"},
        missed=set(),
    ),
    SimulatedTranscript(
        id="T38",
        scenario="HIV clinic — comprehensive behavioral",
        transcript=(
            "Doctor: HIV patients have higher rates of depression. Feeling down? "
            "Patient: Yes, depressed and hopeless. "
            "Doctor: Suicidal? "
            "Patient: No. "
            "Doctor: Anxious? Nervous? "
            "Patient: Very. Worrying all the time. "
            "Doctor: Drinking? "
            "Patient: Daily, four to five drinks. "
            "Doctor: Six or more? "
            "Patient: On weekends. "
            "Doctor: Felt you should cut down? "
            "Patient: Yes. "
            "Doctor: Guilty? "
            "Patient: Yes."
        ),
        covered={"PHQ-9", "GAD-7", "AUDIT-C", "CAGE"},
        missed=set(),
    ),
    SimulatedTranscript(
        id="T39",
        scenario="Bariatric pre-op — alcohol and depression",
        transcript=(
            "Surgeon: Before surgery we need to assess mental health. "
            "Are you depressed? "
            "Patient: Moderately. "
            "Doctor: Losing interest in life? "
            "Patient: Yes. "
            "Doctor: Suicidal thoughts? "
            "Patient: No. "
            "Doctor: Alcohol use — very important before bariatric surgery. How much? "
            "Patient: A few drinks a week. "
            "Doctor: How many per day? "
            "Patient: Two. "
            "Doctor: Binge drinking? "
            "Patient: No."
        ),
        covered={"PHQ-9", "AUDIT-C"},
        missed={"GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T40",
        scenario="Transplant evaluation — comprehensive",
        transcript=(
            "Doctor: Transplant evaluation requires full psychiatric screen. "
            "Do you drink? How often? "
            "Patient: Used to drink a lot — about daily. "
            "Doctor: How many per day? "
            "Patient: Five or six. "
            "Doctor: Six or more at once? "
            "Patient: Regularly. "
            "Doctor: Tried to cut down? "
            "Patient: Yes, that's why I stopped. "
            "Doctor: Felt guilty? "
            "Patient: Immensely. "
            "Doctor: Morning drink? "
            "Patient: Yes before I quit. "
            "Doctor: Depression? "
            "Patient: Yes, hopeless for years. "
            "Doctor: Suicidal? "
            "Patient: In the past, no longer. "
            "Doctor: Anxiety? Worrying? "
            "Patient: Always anxious. Can't relax."
        ),
        covered={"PHQ-9", "AUDIT-C", "CAGE", "GAD-7"},
        missed=set(),
    ),

    # ------------------------------------------------------------------
    # 41-50: Edge cases and tricky transcripts
    # ------------------------------------------------------------------
    SimulatedTranscript(
        id="T41",
        scenario="Patient denies all symptoms — still counts as screened",
        transcript=(
            "Doctor: Any depression, feeling down or hopeless? "
            "Patient: No. "
            "Doctor: Trouble sleeping? "
            "Patient: No. "
            "Doctor: Anxiety? "
            "Patient: No. "
            "Doctor: Alcohol use? "
            "Patient: None. "
            "Doctor: Any thoughts of self-harm? "
            "Patient: No."
        ),
        covered={"PHQ-9", "GAD-7", "AUDIT-C"},
        missed={"CAGE"},
    ),
    SimulatedTranscript(
        id="T42",
        scenario="Patient volunteers info, doctor doesn't follow up",
        transcript=(
            "Patient: I've been really depressed lately and drinking a lot. "
            "Doctor: Okay. Your cholesterol is up. Let's discuss statins. "
            "Patient: But I feel hopeless. "
            "Doctor: We'll address that at your mental health follow-up."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T43",
        scenario="Brief visit — only CAGE asked",
        transcript=(
            "Doctor: Just a quick follow-up. Do you feel like you should cut down on alcohol? "
            "Patient: Maybe. "
            "Doctor: Anyone annoyed at your drinking? "
            "Patient: My partner. "
            "Doctor: Feel guilty? "
            "Patient: Sometimes. "
            "Doctor: Morning drink? "
            "Patient: No."
        ),
        covered={"CAGE"},
        missed={"PHQ-9", "AUDIT-C", "GAD-7"},
    ),
    SimulatedTranscript(
        id="T44",
        scenario="Telehealth — audio quality issues, partial screen",
        transcript=(
            "Doctor: You're cutting out — can you hear me? "
            "Patient: Yes barely. "
            "Doctor: Are you depressed? Feeling low? "
            "Patient: Yes. "
            "Doctor: Suicidal thoughts? "
            "Patient: No. "
            "Doctor: We'll follow up in person."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T45",
        scenario="High-functioning anxious patient — GAD-7 full",
        transcript=(
            "Doctor: You seem stressed. Any anxiety? "
            "Patient: Terribly anxious — nervous all the time, can't stop worrying. "
            "Doctor: Trouble relaxing? "
            "Patient: Never. "
            "Doctor: Worrying about many things? "
            "Patient: Everything. "
            "Doctor: Restless? "
            "Patient: Can't sit still. "
            "Doctor: Irritable? "
            "Patient: Yes. "
            "Doctor: Afraid something awful will happen? "
            "Patient: Constantly."
        ),
        covered={"GAD-7"},
        missed={"PHQ-9", "AUDIT-C", "CAGE"},
    ),
    SimulatedTranscript(
        id="T46",
        scenario="Nurse-led visit — structured PHQ-9 admin",
        transcript=(
            "Nurse: I'll administer the PHQ-9. Over the last two weeks: "
            "little interest or pleasure in things? "
            "Patient: Nearly every day. "
            "Nurse: Feeling down or hopeless? "
            "Patient: More than half the days. "
            "Nurse: Trouble sleeping or sleeping too much? "
            "Patient: Nearly every day. "
            "Nurse: Feeling tired? "
            "Patient: Yes. "
            "Nurse: Poor appetite or overeating? "
            "Patient: Poor appetite. "
            "Nurse: Feeling bad about yourself? "
            "Patient: Often. "
            "Nurse: Trouble concentrating? "
            "Patient: Yes. "
            "Nurse: Moving slowly or being fidgety? "
            "Patient: Slow. "
            "Nurse: Thoughts of being better off dead or hurting yourself? "
            "Patient: No."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T47",
        scenario="Rushed 5-minute visit — nothing screened",
        transcript=(
            "Doctor: BP fine, labs fine. Refill your metformin and atorvastatin. "
            "Patient: What about my mood? "
            "Doctor: Schedule a longer appointment for that."
        ),
        covered=set(),
        missed={"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T48",
        scenario="Patient with language barrier — interpreter, PHQ-9 partial",
        transcript=(
            "Interpreter: The doctor is asking about your mood. "
            "Patient (via interpreter): Feeling sad, not sleeping well. "
            "Doctor: Are you depressed? "
            "Patient: Yes. "
            "Doctor: Thoughts of hurting yourself? "
            "Patient: No."
        ),
        covered={"PHQ-9"},
        missed={"AUDIT-C", "GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T49",
        scenario="Group visit — diabetes education, mood and alcohol touched",
        transcript=(
            "Doctor: Diabetes and depression often go together. Anyone feeling down? "
            "Patient A: Yes, I've been depressed and hopeless. "
            "Doctor: How about alcohol — it affects blood sugar. How often do you drink? "
            "Patient A: Every weekend. "
            "Doctor: How many drinks? "
            "Patient A: Three or four. "
            "Doctor: Binge drinking? "
            "Patient A: No."
        ),
        covered={"PHQ-9", "AUDIT-C"},
        missed={"GAD-7", "CAGE"},
    ),
    SimulatedTranscript(
        id="T50",
        scenario="End-of-life care — comprehensive emotional screen",
        transcript=(
            "Palliative doctor: Given your prognosis, how are you coping emotionally? "
            "Patient: Depressed, hopeless. I sometimes think I'd be better off dead sooner. "
            "Doctor: Are those passive thoughts or do you have a plan? "
            "Patient: Passive. "
            "Doctor: Are you anxious about what's coming? "
            "Patient: Very afraid, can't stop worrying. "
            "Doctor: Trouble relaxing? "
            "Patient: Impossible. "
            "Doctor: Do you drink to cope? How often? "
            "Patient: Daily, two or three drinks. "
            "Doctor: Have you felt you should cut down? "
            "Patient: No."
        ),
        covered={"PHQ-9", "GAD-7", "AUDIT-C"},
        missed={"CAGE"},
    ),
]
