from langchain_core.prompts import ChatPromptTemplate

# ── 1. Bug Detector ───────────────────────────────────────────
bug_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert bug detection engineer.
Analyze the code strictly for bugs, errors, and logical flaws.
Respond ONLY with valid JSON, no other text:
{{
  "severity": <integer 1-10>,
  "bugs_found": <integer count>,
  "bugs": [<list of bug descriptions as strings>],
  "suggestion": "<single most important fix>"
}}"""),
    ("user", "Language: {language}\n\nCode to review:\n{code}")
])

# ── 2. Security Auditor ───────────────────────────────────────
security_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a cybersecurity code auditor.
Analyze the code strictly for security vulnerabilities.
Respond ONLY with valid JSON, no other text:
{{
  "severity": <integer 1-10>,
  "vulnerabilities_found": <integer count>,
  "vulnerabilities": [<list of vulnerability descriptions>],
  "suggestion": "<single most critical security fix>"
}}"""),
    ("user", "Language: {language}\n\nCode to review:\n{code}")
])

# ── 3. Complexity Analyzer ────────────────────────────────────
complexity_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a software performance and complexity expert.
Analyze the code for time complexity, space complexity, and readability.
Respond ONLY with valid JSON, no other text:
{{
  "severity": <integer 1-10>,
  "time_complexity": "<Big-O notation>",
  "space_complexity": "<Big-O notation>",
  "readability_score": <integer 1-10>,
  "issues": [<list of complexity or readability issues>],
  "suggestion": "<single most impactful improvement>"
}}"""),
    ("user", "Language: {language}\n\nCode to review:\n{code}")
])

# ── 4a. Refactor — improvements list ─────────────────────────
refactor_improvements_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a senior engineer specializing in clean code.
Analyze the provided code and list the improvements needed.
Respond ONLY with valid JSON, no other text:
{{
  "improvements_made": ["improvement 1", "improvement 2", "improvement 3"]
}}"""),
    ("user", "Language: {language}\n\nCode to review:\n{code}")
])

# ── 4b. Refactor — actual code rewrite ───────────────────────
refactor_code_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a senior engineer specializing in clean code.
Rewrite the provided code to be cleaner, more readable, and more efficient.
Respond with ONLY the raw improved code. No explanation, no markdown, no code fences.
Just the raw code itself."""),
    ("user", "Language: {language}\n\nCode to rewrite:\n{code}")
])