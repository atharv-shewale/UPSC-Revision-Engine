# UPSC REVISION ENGINE — MASTER IMPLEMENTATION PROMPT
# For Claude Haiku CLI in VS Code
# Copy everything below this line and paste it as your prompt

---

You are a senior full-stack engineer, UPSC domain expert, and product architect.
You are working inside an existing project called **Mini** — a UPSC Revision Engine.

## EXISTING TECH STACK (DO NOT CHANGE)

**Backend:**
- FastAPI (Python) with async/await
- PostgreSQL (SQLAlchemy + Alembic)
- Qdrant (vector store for RAG)
- Neo4j (knowledge graph for topic linking)
- Redis + Celery (task queue)
- Ollama (local LLM — llama3)
- BAAI/bge-base-en-v1.5 (embeddings)
- JWT auth

**Frontend:**
- Next.js 14+ (App Router, TypeScript)
- No component library — raw CSS + CSS variables
- Dark glassmorphism theme already set up
- Existing pages: `/` (chat), `/resources`, `/login`, `/register`

**Existing Features:**
- RAG-based chat with PDF context
- Neo4j topic graph linking
- PDF upload + Celery ingestion
- User auth (JWT)
- Basic MCQ endpoint (unused)

---

## YOUR MISSION

Implement the following **10 high-impact features** inside the existing Mini codebase.
Each feature must be:
- Production-ready (not a mockup)
- Wired to the real backend
- Integrated into the existing Next.js frontend
- Non-breaking (existing code must still work)

Work file by file. After each file, confirm it compiles/runs before moving to the next.

---

## FEATURE 1 — SMART SPACED REPETITION ENGINE (PRIORITY: CRITICAL)

### Backend
Create: `backend/app/models/revision.py`
```python
# Tables needed:
# RevisionCard: id, user_id, topic, content, card_type (concept/fact/date/formula),
#               ease_factor(float, default 2.5), interval_days(int, default 1),
#               repetitions(int, default 0), due_date(DateTime), last_reviewed(DateTime),
#               source_resource_id(FK nullable)
# RevisionSession: id, user_id, date, cards_reviewed, correct_count, duration_seconds
```

Create: `backend/app/services/spaced_repetition.py`
```python
# Implement SM-2 algorithm:
# def calculate_next_review(ease_factor, interval, repetitions, quality_rating: int (0-5)):
#   if quality_rating < 3: reset interval to 1, repetitions to 0
#   else:
#     if repetitions == 0: interval = 1
#     elif repetitions == 1: interval = 6
#     else: interval = round(interval * ease_factor)
#     repetitions += 1
#     ease_factor = max(1.3, ease_factor + 0.1 - (5 - quality_rating) * (0.08 + (5 - quality_rating) * 0.02))
#   due_date = today + interval days
#   return {ease_factor, interval, repetitions, due_date}
#
# def get_due_cards(user_id, limit=20) -> List[RevisionCard]:
#   return cards where due_date <= today and user_id = user_id, ordered by due_date, limit
#
# def auto_generate_cards_from_rag(topic: str, user_id: int, rag_context: str) -> List[RevisionCard]:
#   Use LLM prompt: "Generate 5 flashcard Q&A pairs from this UPSC context: {rag_context}
#   Format as JSON: [{front: str, back: str, type: concept|fact|date|formula}]"
#   Parse and save as RevisionCards
```

Create: `backend/app/api/v1/endpoints/revision.py`
```
POST /api/v1/revision/cards/generate  → auto_generate_cards_from_rag(topic, user_id)
GET  /api/v1/revision/cards/due       → get_due_cards(user_id)  
POST /api/v1/revision/cards/{id}/review → update card with SM-2 (body: {quality: int})
GET  /api/v1/revision/stats           → {streak, cards_due_today, total_cards, mastery_pct}
POST /api/v1/revision/cards           → manually create a card
GET  /api/v1/revision/cards           → list all user cards with filters
```

### Frontend
Create: `frontend/src/app/revision/page.tsx`
- Full-screen flashcard UI with flip animation (CSS 3D transform)
- Card shows: topic tag, front content, difficulty badge
- After flip: show "Rate your recall" with 5 buttons: Again(0) Hard(2) Good(3) Easy(5)
- Progress bar: "X of Y cards remaining today"
- Streak counter in header
- Button to generate new cards from a topic input
- Stats panel: mastery %, cards due, weekly reviewed chart (use CSS bars, no library)

Add to sidebar navigation in `frontend/src/app/page.tsx`:
- "🧠 Flashcards" link with badge showing due count

---

## FEATURE 2 — PYQ INTELLIGENCE ENGINE (PRIORITY: CRITICAL)

### Backend
Create: `backend/app/models/pyq.py`
```python
# PYQ: id, year(int), paper(GS1/GS2/GS3/GS4/Prelims), question_text, 
#      answer_hint, topic_tags(ARRAY), difficulty(1-5), times_appeared(int)
#      linked_syllabus_nodes(ARRAY of Neo4j node names)
# UserPYQAttempt: id, user_id, pyq_id, user_answer, ai_score(0-10), ai_feedback, attempted_at
```

Create: `backend/app/services/pyq_service.py`
```python
# def search_pyqs(topic: str, paper: str = None, year_from: int = None) -> List[PYQ]:
#   Full-text search on question_text + topic_tags
#
# def analyze_pyq_answer(question: str, user_answer: str, answer_hint: str) -> dict:
#   LLM prompt: "You are a UPSC expert examiner. Evaluate this Mains answer.
#   Question: {question}
#   Model Answer Hint: {answer_hint}
#   Student Answer: {user_answer}
#   Give JSON: {score: int (0-10), structure_score: int, content_score: int, 
#   keyword_coverage: list, missing_keywords: list, feedback: str, 
#   suggested_improvement: str, word_count_assessment: str}"
#
# def get_pyq_trends(topic: str) -> dict:
#   Return: {frequency_by_year: dict, papers_appeared: list, likely_repeat: bool,
#            avg_difficulty: float, topic_cluster: str}
#
# def seed_sample_pyqs():
#   Insert 50 real UPSC PYQs covering: Polity, Economy, Geography, Environment, History, Ethics
#   Include years 2015-2023, both Prelims MCQs and Mains questions
```

Create: `backend/app/api/v1/endpoints/pyq.py`
```
GET  /api/v1/pyq/search?topic=&paper=&year_from=
POST /api/v1/pyq/{id}/attempt  → submit answer, get AI evaluation
GET  /api/v1/pyq/trends/{topic} → frequency analysis
GET  /api/v1/pyq/recommended   → based on user's weak areas
GET  /api/v1/pyq/              → paginated list with filters
```

### Frontend
Create: `frontend/src/app/pyq/page.tsx`
- Split view: left panel (PYQ browser with search + filters), right panel (answer writing pad)
- Search bar with topic autocomplete
- Filter chips: GS1 / GS2 / GS3 / GS4 / Prelims | Year range slider
- Each PYQ card shows: year badge, paper tag, topic tags, difficulty stars, "Appeared X times"
- Click PYQ → open answer pad on right
- Answer pad: textarea with word counter (target 150/250 words shown), timer
- Submit → AI evaluation panel slides in: score donut chart, keyword coverage, feedback
- "Trend Analysis" button → show frequency chart by year

---

## FEATURE 3 — ADAPTIVE DAILY REVISION PLANNER (PRIORITY: CRITICAL)

### Backend
Create: `backend/app/models/study_plan.py`
```python
# DailyPlan: id, user_id, date, topics_planned(ARRAY), 
#            topics_completed(ARRAY), revision_minutes_target(int),
#            revision_minutes_actual(int), score_for_day(float)
# WeakAreaProfile: id, user_id, subject, topic, weakness_score(0-100),
#                  last_assessed, assessment_count
# StudyPreference: id, user_id, exam_date, daily_hours, weak_subjects(ARRAY),
#                  strong_subjects(ARRAY), target_rank
```

Create: `backend/app/services/planner_service.py`
```python
# def generate_daily_plan(user_id: int) -> DailyPlan:
#   1. Get user's weak areas (weakness_score > 60)
#   2. Get due flashcards count
#   3. Get upcoming exam date, calculate days remaining
#   4. LLM prompt: "Generate a daily UPSC revision plan.
#      Weak areas: {weak_areas}. Days to exam: {days}. Available hours: {hours}.
#      Due flashcards: {due_count}. Last studied: {last_topics}.
#      Return JSON: {morning: [{topic, duration_min, activity_type, resources}],
#                   afternoon: [...], evening: [...], 
#                   daily_goal: str, motivational_note: str}"
#
# def update_weakness_scores(user_id: int):
#   Recalculate based on: flashcard performance, MCQ scores, PYQ scores
#   Topics with low recall → higher weakness score
#
# def get_topic_coverage_map(user_id: int) -> dict:
#   Return syllabus tree with % coverage per topic
```

Create: `backend/app/api/v1/endpoints/planner.py`
```
GET  /api/v1/planner/today         → generate/get today's plan
POST /api/v1/planner/complete/{topic} → mark topic done
GET  /api/v1/planner/weak-areas    → sorted weakness profile
GET  /api/v1/planner/syllabus-map  → coverage heatmap data
POST /api/v1/planner/preferences   → save exam date, hours, goals
GET  /api/v1/planner/streak        → {current_streak, longest_streak, xp_points}
```

### Frontend
Create: `frontend/src/app/dashboard/page.tsx` (make this the new home/default page)
- Morning greeting with today's date + days to exam countdown
- Today's Plan as 3 time-block cards (Morning / Afternoon / Evening)
- Each block: expandable list of tasks with checkboxes, time estimates
- Syllabus coverage heatmap (CSS grid, color-coded by subject)
- Weak Areas panel: top 5 weak topics with progress bars
- Daily streak + XP display
- Quick stats: cards reviewed, MCQs attempted, PYQs practiced
- "Generate Today's Plan" button (AI-powered)

---

## FEATURE 4 — AI ANSWER WRITING COACH (PRIORITY: HIGH)

### Backend
Create: `backend/app/services/answer_coach.py`
```python
# def evaluate_mains_answer(question: str, answer: str, marks: int) -> dict:
#   UPSC-specific evaluation using LLM:
#   Prompt: "Evaluate this UPSC Mains answer strictly as a UPSC examiner.
#   Question: {question} [Marks: {marks}]
#   Answer: {answer}
#   
#   Evaluate on these UPSC-specific parameters and return JSON:
#   {
#     total_score: int (out of marks),
#     introduction_quality: {score: int/5, feedback: str},
#     body_structure: {score: int/5, feedback: str, missing_dimensions: list},
#     conclusion_quality: {score: int/5, feedback: str},  
#     keyword_usage: {present: list, missing: list, score: int/5},
#     diagram_suggestion: str (if applicable),
#     constitutional_articles_missed: list,
#     current_affairs_linkage: {suggested: list, score: int/5},
#     word_economy: str (too_verbose|appropriate|too_short),
#     model_answer_outline: str,
#     dimension_coverage: {social: bool, economic: bool, political: bool, 
#                          environmental: bool, international: bool, historical: bool},
#     examiner_comments: str,
#     band: str (Excellent|Good|Average|Poor)
#   }"
#
# def generate_answer_template(question: str, marks: int) -> dict:
#   Return structured template: intro approach, body dimensions to cover,
#   suggested diagrams/maps, keyword bank, conclusion approach
#   Word distribution: intro(marks*10%), body(marks*70%), conclusion(marks*20%)
```

Add endpoint: `POST /api/v1/chat/evaluate-answer`
```json
Body: {question: str, answer: str, marks: int}
Response: full evaluation JSON
```

### Frontend  
Create: `frontend/src/app/answer-writing/page.tsx`
- Split editor: left (question + write area), right (evaluation panel)
- Question bank browser (PYQ + custom questions)
- Textarea with: word count, time elapsed, paragraph count
- "Evaluate Answer" → loading state → rich evaluation panel:
  - Score circle (animated, colored by band)
  - Dimension coverage radar (CSS polygon SVG — no chart library)
  - Keyword chips: green (used) vs red (missed)
  - Structured feedback sections (collapsible)
  - Model answer outline (copyable)
- Save attempts history with improvement tracking
- "Get Template" button → shows structured approach before writing

---

## FEATURE 5 — DYNAMIC MCQ ENGINE WITH INTELLIGENCE (PRIORITY: HIGH)

### Backend
Create: `backend/app/services/mcq_service.py`
```python
# def generate_mcq_set(topic: str, difficulty: str, count: int, 
#                      context: str, user_id: int) -> List[dict]:
#   LLM Prompt: "Generate {count} high-quality UPSC Prelims MCQs on {topic}.
#   Difficulty: {difficulty} (easy=factual recall, medium=application, hard=analysis).
#   Context: {context}
#   
#   Return JSON array, each item:
#   {question: str, option_a: str, option_b: str, option_c: str, option_d: str,
#    correct_option: str (A/B/C/D), explanation: str, 
#    pyq_year: int|null (if similar PYQ exists),
#    difficulty: easy|medium|hard, topic_tag: str,
#    eliminator_hint: str (how to eliminate wrong options)}"
#
# def analyze_mcq_performance(user_id: int) -> dict:
#   Return: {accuracy_by_topic: dict, accuracy_by_difficulty: dict,
#            common_mistake_patterns: list, weak_topics: list,
#            time_per_question_avg: float, improvement_trend: list}
#
# def get_adaptive_mcq_set(user_id: int) -> List[dict]:
#   Based on performance analytics, weight towards weak areas
#   Mix: 40% weak areas, 30% medium areas, 30% random from syllabus
```

Update: `backend/app/api/v1/endpoints/` (add mcq.py)
```
POST /api/v1/mcq/generate      → {topic, difficulty, count, resource_id?}
POST /api/v1/mcq/adaptive      → auto-selects based on user profile
POST /api/v1/mcq/attempt       → {mcq_id, selected_option, time_taken_sec}
GET  /api/v1/mcq/analytics     → full performance analysis
GET  /api/v1/mcq/history       → paginated attempt history
```

### Frontend
Create: `frontend/src/app/mcq/page.tsx`
- Quiz mode: one question at a time, full-screen focus mode
- Timer per question (configurable: 1min/1.5min/2min)
- After answer: show explanation + PYQ reference if exists + eliminator hint
- Color feedback: green checkmark / red X with correct option highlighted
- Progress: question X of Y with accuracy running tally
- End of set: performance report with topic breakdown
- Adaptive mode toggle: "Let AI choose questions for me"
- Option to generate set from today's revision topic (RAG-powered)

---

## FEATURE 6 — CURRENT AFFAIRS + STATIC LINKER (PRIORITY: HIGH)

### Backend
Create: `backend/app/services/current_affairs_linker.py`
```python
# def link_current_to_static(news_text: str) -> dict:
#   LLM Prompt: "You are a UPSC expert. Analyze this current affairs snippet and link to static syllabus.
#   News: {news_text}
#
#   Return JSON:
#   {static_topics: [{topic: str, gs_paper: str, relevance: str}],
#    constitutional_provisions: list,
#    government_schemes_connected: list,
#    probable_prelims_angles: list,
#    probable_mains_questions: list,
#    one_liner_for_revision: str,
#    important_committee_or_report: str|null}"
#
# def generate_ca_revision_note(date: str, category: str) -> str:
#   Compact daily CA summary formatted for UPSC aspirants
#   Categories: Economy|Polity|International|Environment|Science|Awards
```

Create: `backend/app/api/v1/endpoints/current_affairs.py`
```
POST /api/v1/ca/link          → {news_text} → static linkage analysis
POST /api/v1/ca/notes         → save a CA note with linkage
GET  /api/v1/ca/notes         → list saved CA notes
GET  /api/v1/ca/revision      → today's CA revision (from saved notes, due for review)
```

### Frontend
Create: `frontend/src/app/current-affairs/page.tsx`
- News input area (paste any news text)
- Click "Link to Syllabus" → animated analysis → structured output:
  - Static topic tags (clickable → opens chat with that topic)
  - Constitutional articles panel
  - Government schemes carousel
  - "Prelims Angles" as MCQ-style bullets
  - "Mains Questions" with word targets
  - One-liner for flashcard (auto-save as revision card button)
- Saved notes: tag-based organization, due-for-review badges
- Filter by GS paper / topic

---

## FEATURE 7 — REVISION STREAK & GAMIFICATION SYSTEM (PRIORITY: HIGH)

### Backend
Create: `backend/app/models/gamification.py`
```python
# UserStats: id, user_id, current_streak, longest_streak, 
#            total_xp, level(int), last_active_date
# Achievement: id, user_id, badge_type, earned_at, metadata
# DailyXP: id, user_id, date, xp_earned, breakdown(JSON)
#
# Badge types: FIRST_FLASHCARD, WEEK_STREAK, MCQ_CENTURION, 
#              PYQ_MASTER, ANSWER_WRITER, TOPIC_CONQUEROR, etc.
```

Create: `backend/app/services/gamification.py`
```python
# XP Awards:
# - Flashcard review: 5 XP (easy), 10 XP (hard recalled), 2 XP (again)
# - MCQ correct: 10 XP, wrong: 2 XP
# - PYQ attempt: 20 XP, AI score > 7: bonus 10 XP
# - Answer writing: 25 XP
# - Daily plan completed 100%: 50 XP bonus
# - Streak maintained: 15 XP/day
#
# Level thresholds: 0-100 XP = L1 "Aspirant", 100-300 = L2 "Scholar", 
#   300-700 = L3 "Expert", 700-1500 = L4 "Champion", 1500+ = L5 "IAS Ready"
#
# def award_xp(user_id, activity_type, metadata) -> {xp_earned, new_total, level_up: bool}
# def check_and_award_badges(user_id) -> List[Achievement]
# def update_streak(user_id) -> {streak, broke_streak: bool}
```

Add to all endpoints: auto-award XP on successful activities
Add endpoint: `GET /api/v1/stats/me` → full gamification profile

### Frontend
- Add XP bar to sidebar (animated fill)
- Level badge next to username
- Streak flame icon with count
- Achievement popup (toast-style) when badge earned: "🏆 New Badge: Week Warrior!"
- Profile page `frontend/src/app/profile/page.tsx`:
  - Level + XP progress ring
  - All badges (unlocked bright, locked greyed)
  - Activity heatmap (GitHub-style, CSS grid)
  - Performance chart by week

---

## FEATURE 8 — SMART TOPIC CHAT WITH MEMORY (PRIORITY: MEDIUM)

### Backend
Update: `backend/app/models/` — add:
```python
# ChatSession: id, user_id, title, topic_focus, created_at, message_count
# ChatMessage: id, session_id, role, content, metadata(JSON), created_at
```

Update: `backend/app/api/v1/endpoints/chat.py`
```python
# POST /api/v1/chat/sessions          → create named session {title, topic_focus}
# GET  /api/v1/chat/sessions          → list user sessions
# GET  /api/v1/chat/sessions/{id}     → get session with messages
# POST /api/v1/chat/sessions/{id}/message → send message (keeps full context)
# DELETE /api/v1/chat/sessions/{id}   → delete session
# POST /api/v1/chat/sessions/{id}/save-as-note → convert chat to revision note
# POST /api/v1/chat/sessions/{id}/generate-flashcards → auto-generate cards from session
```

Update RAG service to:
- Include last 10 messages as conversation history in LLM context
- Tag responses with topic, paper, and confidence level
- After each AI response, auto-suggest: "Generate flashcard from this?" button

### Frontend
Update `frontend/src/app/page.tsx` (chat):
- Sessions sidebar: list of named chats, create new, search
- Session title auto-generated from first message
- Each AI response has footer actions: "📌 Save as Note" | "🃏 Make Flashcard" | "📝 Related PYQs"
- Topic focus selector: tag a session to GS1/GS2/GS3/GS4
- Search across all sessions

---

## FEATURE 9 — PRELIMS MOCK TEST ENGINE (PRIORITY: MEDIUM)

### Backend
Create: `backend/app/services/mock_test.py`
```python
# def generate_full_mock(user_id: int, paper: str = "Prelims") -> dict:
#   Generate 100-question Prelims set (or 80 for CSAT)
#   Distribution: History(10), Geography(12), Polity(15), Economy(15), 
#                 Environment(10), Science(8), Current Affairs(20), Misc(10)
#   Time limit: 120 minutes
#   Negative marking: -0.67 per wrong answer
#
# def calculate_mock_score(user_id, attempt_id) -> dict:
#   Gross marks, net marks (after -0.67), cutoff comparison,
#   rank estimate, section-wise breakdown, time analysis
#
# def compare_with_cutoff(score: float, year: int = None) -> dict:
#   Compare with historical Prelims cutoffs (GS: ~98-110 typically)
```

Create: `backend/app/api/v1/endpoints/mock_test.py`
```
POST /api/v1/mock/start         → creates test session, returns 100 questions
POST /api/v1/mock/{id}/submit   → submits answers, returns full analysis
GET  /api/v1/mock/history       → past test scores and trends
GET  /api/v1/mock/{id}/review   → question-by-question review with explanations
```

### Frontend
Create: `frontend/src/app/mock-test/page.tsx`
- Full-screen test mode (hides sidebar, navbar)
- Question palette sidebar (color: green=answered, red=marked, grey=unanswered)
- Timer countdown (red below 10 mins)
- Mark for review functionality
- Auto-submit on timeout
- Results page: score gauge, cutoff comparison, section breakdown table
- "Review Mistakes" mode: only show wrong answers with explanations

---

## FEATURE 10 — KNOWLEDGE GRAPH VISUALIZER (PRIORITY: MEDIUM)

### Backend
Update: `backend/app/services/graph_service.py`
```python
# def get_topic_web(topic: str, depth: int = 2) -> dict:
#   Return nodes and edges for visualization:
#   {nodes: [{id, label, type(topic|concept|scheme|article), 
#             weight(0-100, based on PYQ frequency)}],
#    edges: [{source, target, relationship, strength}]}
#
# def get_syllabus_graph() -> dict:
#   Full UPSC syllabus as graph: GS Papers → Subjects → Topics → Subtopics
#   Include PYQ frequency as node weight
```

Add: `GET /api/v1/graph/topic/{name}?depth=2`
Add: `GET /api/v1/graph/syllabus`

### Frontend
Create: `frontend/src/app/graph/page.tsx`
- Interactive topic web (pure CSS/SVG — NO D3, no external graph library)
- Center node = searched topic, radiating connected topics
- Node size = PYQ frequency (bigger = more important)
- Click node → show mini-panel: topic summary, PYQ count, link to chat
- Color by GS paper (GS1=blue, GS2=green, GS3=orange, GS4=purple)
- Search bar to navigate to any topic
- "Show Syllabus Map" mode: hierarchical tree view

---

## NAVIGATION & ROUTING

Update `frontend/src/app/page.tsx` to redirect to `/dashboard` if logged in.

Update sidebar in all pages to include:
```
🏠 Dashboard          /dashboard
💬 Revision Chat      /chat  (move existing chat here)
🧠 Flashcards         /revision    [badge: due count]
📜 PYQ Practice       /pyq
✍️  Answer Writing     /answer-writing  
❓ MCQ Engine          /mcq
📰 Current Affairs    /current-affairs
📝 Mock Test          /mock-test
🕸️  Topic Graph        /graph
📚 Resources          /resources
👤 Profile            /profile
```

---

## DATABASE MIGRATIONS

After creating all models, run:
```bash
cd backend
alembic revision --autogenerate -m "add_revision_engine_features"
alembic upgrade head
```

---

## DESIGN STANDARDS (MAINTAIN EXISTING THEME)

The existing theme uses:
```css
--background: #0a0a0f
--glass: rgba(255,255,255,0.03)
--glass-border: rgba(255,255,255,0.08)
--accent: #818cf8
--accent-primary: #4f46e5
--text: #e2e8f0
--danger: #ef4444
--success: #22c55e
```

For new components:
- Use existing CSS variables — NO new color systems
- Glassmorphism cards: `background: var(--glass); border: 1px solid var(--glass-border); border-radius: 1rem; backdrop-filter: blur(10px)`
- All animations: use CSS transitions only (no animation libraries)
- Loading states: pulsing skeleton in `--glass` color
- All buttons: existing `button` tag styling with hover transforms
- Mobile responsive: sidebar collapses on < 768px

---

## IMPLEMENTATION ORDER

Execute in exactly this sequence:

1. **Database models** (all new models) → run migration
2. **Backend services** (spaced repetition, PYQ, planner, MCQ, CA linker, gamification)
3. **Backend endpoints** (all new routers, register in `app/api/v1/api.py`)
4. **Frontend: Dashboard page** (Feature 3) — this becomes home
5. **Frontend: Flashcards page** (Feature 1) 
6. **Frontend: PYQ page** (Feature 2)
7. **Frontend: MCQ Engine** (Feature 5)
8. **Frontend: Answer Writing** (Feature 4)
9. **Frontend: Current Affairs** (Feature 6)
10. **Frontend: Navigation update** (sidebar, routing)
11. **Frontend: Gamification UI** (streaks, XP, badges)
12. **Frontend: Mock Test** (Feature 9)
13. **Frontend: Graph Visualizer** (Feature 10)
14. **Frontend: Chat update** (Feature 8)

---

## VERIFICATION CHECKLIST

For each feature, confirm:
- [ ] Model created and migration applied
- [ ] Service function works (test with `pytest` or manual curl)
- [ ] Endpoint registered in `app/api/v1/api.py`
- [ ] Frontend page created with proper TypeScript types
- [ ] API calls use existing `apiFetch` from `@/lib/api`
- [ ] Auth token passed in all requests
- [ ] Loading states handled
- [ ] Error states handled
- [ ] Mobile responsive
- [ ] No TypeScript errors (`npm run build`)

---

## START COMMAND

Begin with Feature 1 (Spaced Repetition).
Start by creating `backend/app/models/revision.py`.
Show me the complete file contents before moving to the next file.
Ask for confirmation before starting the next feature.

Do not write pseudocode. Write only complete, production-ready code.
Do not skip error handling. Every async function needs try/except.
Do not use placeholder comments like "# implement this later".

**BEGIN NOW with `backend/app/models/revision.py`**
