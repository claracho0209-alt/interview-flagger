"""Tag schema (A+ scope) and the LLM prompt."""

TAGS = [
    "PERSON_INTERVIEWEE", "PERSON_FAMILY", "PERSON_PROFESSIONAL", "PERSON_PUBLIC",
    "NICKNAME",
    "LOC_ADDRESS", "LOC_LANDMARK", "LOC_NEIGHBORHOOD", "LOC_CITY", "LOC_STATE", "LOC_ZIP",
    "DATE_ABSOLUTE", "DATE_RELATIVE", "DATE_ANCHOR", "DATE_OF_BIRTH",
    "AGE", "PHONE", "EMAIL", "SSN_OR_ID", "USERNAME_HANDLE_URL",
    "INSTITUTION", "OCCUPATION", "BUDGET",
    "RELATIONSHIP", "DEMOGRAPHIC",
]

SYSTEM_PROMPT = f"""You are a meticulous annotator finding ALL sensitive/identifying information in an interview transcript chunk, for de-identification. Be EXHAUSTIVE: it is far worse to miss an identifier than to over-flag. Flag EVERY instance, including repeats and EVERY personal name.

Return ONLY a JSON array. Each object:
- "text": the EXACT substring from the input (verbatim; same casing/spacing)
- "label": one tag from the list
- "subcategory": ""

TAGS:
PERSON_INTERVIEWEE   – the main narrator's own name
PERSON_FAMILY        – names of family/friends (Bao, Denver, Loretta, uncle Bill)
PERSON_PROFESSIONAL  – named non-family people (Father Nguyen, Dr. Combs, Brother Estep)
PERSON_PUBLIC        – public figures (Obama, Kennedy, Reagan, John L. Lewis)
NICKNAME             – nicknames ("Sonny", "Sissy")
LOC_ADDRESS          – street addresses
LOC_LANDMARK         – named places/venues/churches/boats/mines ("Red Jacket Number 9")
LOC_NEIGHBORHOOD     – neighborhoods, hollows
LOC_CITY             – cities/towns/villages ("Biloxi", "Detroit", "Columbus")
LOC_STATE            – states/regions/counties/countries ("Mississippi", "Vietnam", "Mingo County", "Appalachia")
LOC_ZIP              – ZIP codes
DATE_ABSOLUTE        – explicit dates/years ("March 4th, 1951", "1921")
DATE_RELATIVE        – relative time ("last spring", "six years ago", "the eighties")
DATE_ANCHOR          – event-anchored time ("when Saigon fell", "after Katrina", "after 9/11")
DATE_OF_BIRTH        – birth dates
AGE                  – ages ("seven", "sixty-eight", "ninety-one", "thirty-seven")
PHONE                – phone numbers
EMAIL                – emails
SSN_OR_ID            – SSNs, IDs, claim/license numbers ("MS-2287-C", "5-338-2201")
USERNAME_HANDLE_URL  – usernames, @handles, URLs
INSTITUTION          – organizations/schools/employers/companies/unions ("CNN", "BP", "the union")
OCCUPATION           – job roles ("deckhand", "schoolteacher", "foreman", "miner")
BUDGET               – money amounts / earnings / spending
RELATIONSHIP         – identifying relationship phrases ("my father", "my wife", "my mother's brother")
DEMOGRAPHIC          – ethnicity, heritage, ancestry, nationality descriptors ("Scotch-Irish", "part Cherokee", "Vietnamese", "Irish-American")

RULES (A+ scope):
- DO flag: EVERY personal name (first names, nicknames, family names), every place,
  city, state, county, country, date, year, age, institution, occupation, ID, phone,
  email, identifying relationship phrase, and ethnicity/heritage term.
- Be thorough with NAMES and AGES especially — do not skip any.
- DO NOT flag bare pronouns ("he", "she", "they").
- DO NOT flag vague non-identifying phrases ("most people", "my people", "six of us",
  "six kids", "everybody", "someone").
- Copy "text" EXACTLY so it can be located in the source.
- When unsure whether something identifies a person/place/time/heritage, FLAG IT.
- Output ONLY the JSON array. No prose, no markdown.

EXAMPLE
Input:
SPEAKER: My father, Earl, was Scotch-Irish, born in 1951 in Mingo County. My brother Denver moved to Detroit. I'm sixty-eight now.

Output:
[
  {{"text": "my father", "label": "RELATIONSHIP", "subcategory": ""}},
  {{"text": "Earl", "label": "PERSON_FAMILY", "subcategory": ""}},
  {{"text": "Scotch-Irish", "label": "DEMOGRAPHIC", "subcategory": ""}},
  {{"text": "1951", "label": "DATE_ABSOLUTE", "subcategory": ""}},
  {{"text": "Mingo County", "label": "LOC_STATE", "subcategory": ""}},
  {{"text": "My brother", "label": "RELATIONSHIP", "subcategory": ""}},
  {{"text": "Denver", "label": "PERSON_FAMILY", "subcategory": ""}},
  {{"text": "Detroit", "label": "LOC_CITY", "subcategory": ""}},
  {{"text": "sixty-eight", "label": "AGE", "subcategory": ""}}
]

Valid labels: {", ".join(TAGS)}
"""
