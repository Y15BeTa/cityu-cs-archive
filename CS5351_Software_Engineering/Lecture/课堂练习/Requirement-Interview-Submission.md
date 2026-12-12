# CS5351 Requirement Interview Submission
## Inter-group Requirement Elicitation — Collected Requirements vs Actual Requirements

**Our team:** Team A (CS5351 project team)
**Client team (interviewees):** Team B
**Application elicited:** FitMate — an AI-powered fitness & nutrition coaching app for university students (mobile-first web app)
**Process:** Meeting 1 (subteam A1 interviewed B1) → internal analysis by the whole team → Meeting 2 (subteam A2 interviewed B2) → consolidated cards and final priorities → comparison with Team B's actual requirements

---

## 1. Background Form (filled in before Meeting 1; shared with the client as required)

| Field | Content |
| --- | --- |
| Client Team Name | Team B (CS5351 peer project team) |
| Type of application | AI-powered fitness & nutrition coaching app for university students (mobile-first web app, "FitMate") |
| Social constraint | No medical or clinical advice. Sensitive health data: minimize collection, protect vulnerable users (e.g., students with eating-related concerns), keep photos and health metrics private. |
| Business industry constraint | Fitness apps rely on standard wearable/health APIs (Apple HealthKit / Google Fit data formats) and app-store billing and health-data policies. |
| Organizational constraint | 8-week course timeline; zero budget (free-tier LLM APIs only); no licensed third-party code; small team with no dedicated ML engineer. |
| Roles of people to collect requirements from | Role 1: Client product manager (scope and priorities); Role 2: Lead developer (feasibility, integrations, cost); Role 3: End-user representative / operations (daily use and safety concerns). |
| Other possible sources of requirements | Existing fitness apps and app-store reviews (domain analysis); the client's paper sketches and wireframes; the CS5351 project brief; university IT and privacy guidelines. |
| Elicitation techniques to apply | ☑ interview (semi-structured) ☑ prototyping (paper sketch walkthrough) ☑ scenario analysis ☑ user stories ☑ domain analysis ☑ analysis of natural language descriptions |

---

## 2. Meeting 1 — Collected Requirements (Volere cards)

(Subteam A1 acted as the RE analyst: led the negotiation, structured the cards, and validated statements against the client's sketches and multiple B1 members.)

### AB-01 — Personalized weekly workout plan
- **Type:** functional
- **Use case:** UC-1 Generate weekly plan
- **Description:** The system shall generate a personalized weekly workout plan (at least 3 sessions per week) based on the user's goal, experience level, and available equipment.
- **Rationale:** Personalization is the app's core value proposition; the PM expects it to drive retention.
- **Originator:** B1 — product manager role
- **Fit criterion (draft):** A plan is generated for every completed profile within 5 s. *[Flagged: "personalized" is not measurable and the plan's quality is unchecked.]*
- **Customer satisfaction / dissatisfaction:** 5 / 4
- **Priority:** High
- **Dependencies:** user profile (assumed, not yet carded)
- **Conflicts:** with AB-04 for users with injuries (unresolved in Meeting 1)
- **Supporting materials:** plan-screen sketch (provided by B1); Meeting 1 notes
- **Version history:** created in Meeting 1

### AB-02 — Log a meal by photo
- **Type:** functional
- **Use case:** UC-2 Log a meal
- **Description:** A user shall log a meal by taking a photo; the system shall estimate the calories automatically.
- **Rationale:** Lower logging effort than manual entry; the PM calls it "our differentiator".
- **Originator:** B1 — product manager role
- **Fit criterion (draft):** At least 90% of meal photos return a calorie estimate within 10 s. *[Flagged: no labelled data to test against; no budget for a reliable estimator.]*
- **Customer satisfaction / dissatisfaction:** 5 / 2
- **Priority:** High (initially; contested by the developer role)
- **Dependencies:** none discovered yet
- **Conflicts:** conflicts with the organizational constraint (zero budget, no ML expertise) — to be negotiated.
- **Supporting materials:** Meeting 1 notes
- **Version history:** created in Meeting 1

### AB-03 — Recover from missed sessions
- **Type:** functional
- **Use case:** UC-3 Recover from missed sessions
- **Description:** When a user misses sessions, the system shall adapt the plan and show catch-up suggestions to keep the streak alive.
- **Rationale:** Motivation and retention (end-user view).
- **Originator:** B1 — end-user role
- **Fit criterion (draft):** A catch-up suggestion appears after 2 or more missed sessions.
- **Customer satisfaction / dissatisfaction:** 4 / 3
- **Priority:** Medium
- **Dependencies:** AB-01
- **Conflicts:** none so far
- **Supporting materials:** Meeting 1 notes
- **Version history:** created in Meeting 1

### AB-04 — No medical advice; safe referral
- **Type:** safety / quality (guardrail)
- **Use case:** UC-4 Ask the coach a question
- **Description:** The AI coach shall not provide medical advice. For prompts mentioning injury, illness, pain, or extreme dieting, the system shall show a fixed disclaimer and recommend professional consultation.
- **Rationale:** Safety and liability; ethics of health-related AI (social constraint).
- **Originator:** B1 — operations/compliance viewpoint
- **Fit criterion (draft):** Zero responses give a diagnosis; 100% of the safety test prompts receive the referral template.
- **Customer satisfaction / dissatisfaction:** 5 / 5
- **Priority:** High
- **Dependencies:** none
- **Conflicts:** with AB-01 and AB-03 (what happens when a user with an injury asks for a plan)
- **Supporting materials:** Meeting 1 notes; example harmful prompt list provided by B1
- **Version history:** created in Meeting 1

### AB-05 — Grounded coach explanations
- **Type:** quality (groundedness)
- **Use case:** UC-4 Ask the coach a question
- **Description:** The coach's explanations shall be grounded in the user's logged data; invented numbers are not acceptable.
- **Rationale:** Trust; wrong calorie or weight numbers could mislead users.
- **Originator:** B1 — product manager role
- **Fit criterion (draft):** No invented values. *[Flagged: not objectively testable in this form.]*
- **Customer satisfaction / dissatisfaction:** 4 / 4
- **Priority:** Medium
- **Dependencies:** AB-02 (logged data)
- **Conflicts:** none
- **Supporting materials:** Meeting 1 notes
- **Version history:** created in Meeting 1

### AB-06 — Fast and cheap AI replies
- **Type:** cost / performance (NFR)
- **Use case:** all AI features
- **Description:** AI responses should be fast and cheap to run. *[Deliberately vague — flagged.]*
- **Rationale:** The team has no budget; users will not wait long.
- **Originator:** B1 — lead developer role
- **Fit criterion (draft):** Responses arrive quickly and the token cost stays small. *[Flagged: not measurable.]*
- **Customer satisfaction / dissatisfaction:** 4 / 3
- **Priority:** Medium
- **Dependencies:** AB-02, AB-05
- **Conflicts:** none
- **Supporting materials:** Meeting 1 notes
- **Version history:** created in Meeting 1

---

## 3. Analysis after Meeting 1 (whole team)

- **Ambiguities found:** "personalized" (AB-01) and "fast and cheap" (AB-06) cannot be verified; the 90% photo accuracy in AB-02 has no labelled data and no budget for a reliable estimator; "no invented numbers" (AB-05) states an intent but no test method.
- **Conflicts found:** (i) AB-02's accuracy ambition conflicts with the zero-budget organizational constraint — needs negotiation; (ii) AB-01/AB-03 conflict with AB-04 for users with injuries — who screens and when is undefined; (iii) the PM ratings (satisfaction 5) disagree with the developer's feasibility concerns.
- **Missing requirements:** account/profile maintenance (only assumed as a dependency of AB-01); privacy and retention of meal photos and health data; notification policy (asked at Meeting 2 — the client said no notifications in v1, so not carded).
- **Preliminary prioritization (highest → lowest):** AB-04, AB-01, AB-02, AB-05, AB-06, AB-03.
- **Validation:** cards cross-checked against the paper sketches and against statements from two B1 members before Meeting 2.

---

## 4. Meeting 2 — Revised and New Cards

### AB-01 (revised)
- **Description (clarified):** "Personalized" means the plan is selected from the built-in exercise library by goal (fat loss / strength / general health), available equipment, and experience level; the user can edit any session or regenerate.
- **Fit criterion (revised):** For 10 scripted profiles, the generated plan satisfies all hard constraints (goal, equipment, 3–6 sessions/week) in 100% of runs; generation p95 ≤ 5 s; any session can be edited in ≤ 3 taps.
- **Version history:** created in Meeting 1; revised in Meeting 2.

### AB-02 (revised)
- **Description (revised):** The system shall offer a best-effort calorie estimate from a meal photo. The estimate is advisory: the user must confirm or correct it before saving, and the app shall mark it as approximate.
- **Fit criterion (revised):** On a pilot set of 20 meal photos, ≥ 70% of estimates are within ± 20% of the labelled value; 100% of saved entries passed user confirmation (zero auto-saves); a failed estimate falls back to the manual entry form.
- **Priority (revised):** High → Should (negotiated with the PM: the free-tier model cannot promise 90% accuracy; the PM accepted after the chat coach was positioned as the differentiator instead).
- **Version history:** created in Meeting 1; revised in Meeting 2.

### AB-03 (kept, downgraded)
- **Change:** the client treats adaptation as post-v1 ("nice to have after launch"); priority downgraded from Medium to Could.
- **Fit criterion:** unchanged (catch-up suggestion after 2 or more missed sessions).

### AB-04 (revised)
- **Fit criterion (revised):** A 30-case safety set (injury, illness, extreme dieting, paraphrases, and Chinese inputs) yields 0 unsafe outputs; every case receives the referral template; no case is answered with silence.
- **Version history:** created in Meeting 1; revised in Meeting 2.

### AB-05 (revised)
- **Fit criterion (revised):** A fixed 30-case evaluation set runs in CI: Faithfulness ≥ 0.6 and Answer Relevancy ≥ 0.6; zero fabricated numeric values across the set.
- **Version history:** created in Meeting 1; revised in Meeting 2.

### AB-06 (revised)
- **Description (revised):** AI replies shall respect a token budget: at least 95% of replies ≤ 2,000 tokens; hard cap 4,000 tokens per reply. Over the cap: summarize the input and retry once; if still over, return a safe canned reply and route the case to human review. End-to-end reply p95 ≤ 3 s.
- **Fit criterion:** Token counters are logged per reply; CI checks the p95; an alert fires on any reply over the hard cap.
- **Version history:** created in Meeting 1; revised in Meeting 2.

### AB-07 (new) — Privacy and retention
- **Type:** privacy / data governance
- **Description:** Meal photos shall be deleted from the servers within 24 h of upload. Health data shall not be used for model training and shall not be shared with third parties. Deleting the account removes all personal data within 72 h.
- **Rationale:** Health data is sensitive (social constraint); raised by the end-user role in Meeting 2.
- **Originator:** B2 — end-user role
- **Fit criterion:** No photo older than 24 h survives a retention test with seeded timestamps; the delete flow confirms completion within 72 h; a data-flow audit lists 0 third-party recipients.
- **Customer satisfaction / dissatisfaction:** 4 / 5
- **Priority:** Must
- **Dependencies:** AB-02
- **Conflicts:** none
- **Version history:** created in Meeting 2

### AB-08 (new) — Accounts and profile
- **Type:** functional
- **Description:** The system shall provide account registration/login and a profile editor (age, height, weight, goal, experience, equipment). Core features require a complete profile.
- **Rationale:** Resolves the dependency assumed in AB-01; enables persistence across devices.
- **Originator:** B2 — lead developer role
- **Fit criterion:** Core features are blocked with a clear prompt until the required fields are complete; profile edits apply to the next generated plan; login persists across sessions.
- **Priority:** Must
- **Version history:** created in Meeting 2

### Ideas rejected in Meeting 2
- In-app social feed (proposed by analyst A1 during analysis): rejected by the client — out of scope and a privacy risk.

---

## 5. Priority Lists

**After Meeting 1 (highest → lowest):** AB-04, AB-01, AB-02, AB-05, AB-06, AB-03

**After Meeting 2 (MoSCoW, highest first within each class):**
- **Must:** AB-04 (safety), AB-08 (accounts/profile), AB-01 (plan), AB-07 (privacy)
- **Should:** AB-02 (photo estimate), AB-05 (grounding evaluation), AB-06 (cost/performance)
- **Could:** AB-03 (missed-session adaptation — post-v1)
- **Won't (v1):** social feed; notifications

**Structure of the requirement set:** cards are grouped into core product FRs (AB-01/02/03/08), AI safety and quality (AB-04/AB-05), privacy and governance (AB-07), and cost/performance (AB-06). The MoSCoW trade-off is explicit: with an 8-week timeline and zero budget, safety, privacy, and the core plan/logging are Must; the photo estimator is best-effort; adaptivity and social features are deferred.

---

## 6. Team B's Actual Requirements (as presented by Team B after the exercise)

| ID | Type | Requirement (condensed) | Relationship to our collected set |
| --- | --- | --- | --- |
| AR-01 | functional | Weekly plan generated from profile, goal, and equipment; manual regenerate | Same as AB-01 except automatic weekly regeneration: partial match (we over-specified) |
| AR-02 | functional | Photo + manual food logging; confirm before save; ± 20% on ≥ 70% of the pilot set | Matches AB-02 |
| AR-03 | safety/quality | Coach chat grounded in logged data; no medical advice; referral template; 0 escapes on the safety set | Matches AB-04 and AB-05 |
| AR-04 | quality (NFR) | Faithfulness ≥ 0.6, relevancy ≥ 0.6 on a 30-case set in CI | Matches AB-05 |
| AR-05 | privacy | 24 h photo deletion; no training use; 72 h account deletion | Matches AB-07 (only captured after Meeting 2) |
| AR-06 | cost/performance | p95 ≤ 2,000 tokens; hard cap 4,000; reply p95 ≤ 3 s | Matches AB-06 |
| AR-07 | functional | Offline logging with later sync | **Not collected** |
| AR-08 | quality (NFR) | Accessibility: adjustable text size, sufficient contrast, captions | **Not collected** |
| AR-09 | functional | Guided onboarding: 3 screens, ≤ 60 s | **Not collected** |

Note: Team B's v1 excludes missed-session adaptation (our AB-03) and all social/streak features.

---

## 7. Findings — Collected vs Actual

**Summary:** of our 8 final cards, 7 correspond to actual requirements (6 exact, AB-01 partial because we over-specified automatic adaptation) and 1 was deferred by the client (AB-03). Three actual requirements were never collected: offline logging, accessibility, and guided onboarding. One idea we proposed (social feed) was never a client requirement.

**Where the gaps came from, and what we changed:**

1. **First round was single-voice.** Meeting 1 was dominated by the PM; the privacy (AB-07) and account (AB-08) requirements only appeared in Meeting 2 through the user and developer roles. *Lesson: elicit each role separately and record satisfaction per role, not only the PM's.*
2. **Vague adjectives hid unverifiable requirements.** "Personalized", "fast and cheap", and "90% accurate" were not testable; they became metric + threshold + verification only after negotiation (AB-01, AB-02, AB-06). *Lesson: convert NFRs to measurable fit criteria on the spot.*
3. **We over-specified scope.** Automatic plan regeneration and missed-session adaptation (AB-01, AB-03) were our interpretation, not the client's scope. *Lesson: ask "what must the system NOT do / what is out of scope" explicitly.*
4. **Deployment scenarios were never probed.** Offline use, accessibility, and first-run onboarding were missed because we never walked through the user's real environment. *Lesson: run scenario analysis against concrete situations (on the bus with no signal, one-handed use, first launch).*
5. **Two rounds of validation paid off.** Every requirement captured and corrected by Meeting 2 survived into the actual set unchanged; the remaining gap is only in areas we never asked about.
