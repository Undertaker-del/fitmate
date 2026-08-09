# FitMate — Design Document (v0.1)

## Scope

A fitness-support application with an embedded AI agent, built for real public release and
continuous operation (not a demo). One developer, incremental releases.

## Background / Problem statement

Training and nutrition advice is abundant but static. What lifters actually struggle with is
**adjustment**: what to do *today* given last night's sleep, current soreness, a busy schedule,
and a long-term goal. Human coaches solve this with a daily conversation. FitMate reproduces that
loop with an AI agent grounded on the user's own data.

## User stories

1. As a user, I register weight / age / sex / goal / experience once and get calorie, protein,
   and training targets without reading a textbook.
2. As a user, I answer a 20-second daily check-in (sleep, soreness, motivation, time) and receive
   today's concrete session and meal targets.
3. As a user, I ask the chat agent free-form questions ("swap squats?", "ate ramen, what now?")
   and get answers that reference my profile and logs.
4. As a user, I see my adherence and progress weekly and get the plan adjusted automatically.

## Data model (Supabase)

- `profiles`: user_id, weight_kg, height_cm, age, sex, goal, experience, activity_level
- `checkins`: user_id, date, sleep_score, soreness, motivation, available_min
- `workouts`: user_id, date, exercise, sets, reps, load_kg, rpe
- `meals`: user_id, date, description, kcal, protein_g, carb_g, fat_g
- `plans`: user_id, date, kcal_target, protein_target, session_json, rationale

## Plan engine (deterministic core)

- Energy: Mifflin-St Jeor BMR × activity factor → TDEE; goal offset (cut −400 / bulk +300 / maintain 0).
- Protein: 2.0 g/kg on cut, 1.8 bulk, 1.6 maintain.
- Training: push / pull / legs rotation; volume (sets) scaled by a condition score computed from
  the daily check-in; deload session when condition < threshold; time-capped exercise selection.
- All rules are pure functions with tests — the LLM never invents numbers.

## Agent design (Claude API)

System prompt: coach persona + hard rule "numbers come from tools, not from the model."
Tools: `get_profile`, `get_today_plan`, `log_workout`, `log_meal`, `regenerate_plan(reason)`.
The agent explains and motivates; the engine calculates. This split keeps answers safe,
consistent, and cheap (small context, few tokens).

## Proposal vs alternatives

**Proposal: hybrid (deterministic engine + LLM conversation layer).**

- Alternative A — pure LLM coaching (no engine): rejected. Non-reproducible numbers,
  hallucination risk on nutrition targets, high token cost per interaction, untestable.
- Alternative B — pure rule-based app (no LLM): rejected. Loses the daily-conversation UX that
  differentiates the product; free-form questions ("ate ramen…") are the core value.

## Verify (v0.1 acceptance)

- Engine: `pytest prototype/ -q` green; targets within physiological sanity ranges for the
  standard test profiles (see tests).
- App: onboarding → check-in → today's plan reachable in under 60 s on mobile; deployed on
  Vercel with Supabase auth; ops entry added to `docs/ops-log.md` at each release.

## Tech stack

Next.js (PWA, Vercel deploy — same stack as my task-calendar PWA in production), Supabase
(auth + Postgres + RLS), Claude API (agent), TypeScript app layer over a ported TypeScript
engine (prototype validated in Python first).
