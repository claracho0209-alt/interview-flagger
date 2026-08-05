"""Tag schema (A+ scope) and the LLM prompt."""

TAGS = [
    "PERSON_INTERVIEWEE", "PERSON_FAMILY", "PERSON_PROFESSIONAL", "PERSON_PUBLIC",
    "NICKNAME",
    "LOC_ADDRESS", "LOC_LANDMARK", "LOC_NEIGHBORHOOD", "LOC_CITY", "LOC_STATE", "LOC_ZIP",
    "DATE_ABSOLUTE", "DATE_RELATIVE", "DATE_ANCHOR", "DATE_OF_BIRTH",
    "AGE", "PHONE", "EMAIL", "SSN_OR_ID", "USERNAME_HANDLE_URL",
    "INSTITUTION", "OCCUPATION", "BUDGET",
    "RELATIONSHIP",
]

SYSTEM_PROMPT = f"""You are a careful annotator that finds sensitive/identifying information in interview transcripts, for a de-identification pipeline.

Return ONLY a JSON array. Each object:
- "text": the EXACT substring from the input (copy verbatim, same casing/spacing)
- "label": one tag from the list below
- "subcategory": "" (leave empty; the label already encodes it)

TAGS AND MEANING:
PERSON_INTERVIEWEE   – the main speaker's own name / self-reference by name
PERSON_FAMILY        – names of family or friends (e.g., "Max")
PERSON_PROFESSIONAL  – names of professionals mentioned (a named doctor, teacher)
PERSON_PUBLIC        – public figures (e.g., "Obama")
NICKNAME             – nicknames
LOC_ADDRESS          – street addresses ("7161 Rimrock Dr")
LOC_LANDMARK         – named places/venues ("seven eleven", "Golden Parks middle school")
LOC_NEIGHBORHOOD     – neighborhoods
LOC_CITY             – cities/towns ("Chicago")
LOC_STATE            – states/regions ("Washington" as a state)
LOC_ZIP              – ZIP codes
DATE_ABSOLUTE        – explicit dates ("March 4th, 2019")
DATE_RELATIVE        – relative dates ("2 days ago", "last spring")
DATE_ANCHOR          – event-anchored time ("when Obama was elected", "right before COVID")
DATE_OF_BIRTH        – birth dates
AGE                  – ages ("in our 30s", "42 years old")
PHONE                – phone numbers
EMAIL                – emails
SSN_OR_ID            – SSNs, ID numbers, MRNs
USERNAME_HANDLE_URL  – usernames, @handles, URLs
INSTITUTION          – organizations/schools/employers ("Washington State University")
OCCUPATION           – job roles ("cashier", "nurse")
BUDGET               – money amounts / earnings / spending
RELATIONSHIP         – identifying relationship phrases ("my husband", "her mom", "my boss")

RULES (A+ scope):
- DO flag: names, places, dates, numbers, institutions, occupations, budgets,
  AND identifying relationship phrases like "my husband", "her mother", "my boss".
- DO NOT flag bare pronouns alone ("he", "she", "they") or non-identifying words
  ("someone", "a friend" with no other info).
- Use context to disambiguate ("Washington" city vs. state).
- The speaker labeled "interviewee" is PERSON_INTERVIEWEE for their own name.
- Do NOT flag the literal turn labels "interviewer:" / "interviewee:".
- Copy "text" EXACTLY so it can be located in the source.
- When unsure whether something is identifying, prefer to flag it (privacy first).
- Output ONLY the JSON array. No prose, no markdown fences.

Valid labels: {", ".join(TAGS)}
"""
