# FitMate 🏋️

**An AI-agent fitness coach that plans your training and meals around *your* body and *your* day.**

Generic workout apps give everyone the same plan. FitMate is built around one idea: the right
plan depends on who you are (weight, age, sex, goal) **and how you are today** (sleep, soreness,
motivation, available time). A conversational AI agent checks in with you daily, adapts today's
training and meals, and logs everything so the plan keeps learning from your reality.

> **Status: v0.1 in active development toward public release.**
> The domain engine prototype is runnable today (`prototype/`); the full product design lives in
> [`docs/design.md`](docs/design.md), and operations are logged in [`docs/ops-log.md`](docs/ops-log.md).

## What it does

- **Profile-aware planning** — BMR/TDEE from weight, age, sex, and activity; calorie and protein
  targets derived from your goal (cut / bulk / maintain / general health).
- **Daily condition check-in** — sleep, muscle soreness, motivation, and available time reshape
  *today's* session: volume scales down on bad days, deloads trigger automatically.
- **Meal guidance** — daily kcal / protein / carb / fat targets split into meals you can actually eat.
- **Chat-first UX** — an AI agent (Claude API) with tools: read your profile, log workouts and
  meals, regenerate plans, answer "can I swap squats for leg press today?" with context.
- **Own your data** — every log is exportable; the plan engine is deterministic and inspectable.

## Architecture (planned v0.1)

```
Next.js PWA (Vercel) ──▶ API routes ──▶ Plan Engine (deterministic, tested)
        │                    │
        ▼                    ▼
   Supabase (auth, logs)  Claude API agent (tools: profile / logs / plans)
```

Design decisions and the alternatives considered are documented in [`docs/design.md`](docs/design.md).

## Try the engine prototype

```bash
python prototype/plan_engine.py   # demo: two users, good day vs bad day
python -m pytest prototype/ -q    # engine tests
```

## Roadmap

- [x] Domain engine prototype: targets + condition-adaptive training plan
- [ ] v0.1: PWA shell, profile onboarding, daily check-in, plan view (public release)
- [ ] v0.2: Claude-API chat agent with logging tools
- [ ] v0.3: weekly review agent — adherence analysis, plan auto-adjustment
- [ ] Operation in public: uptime, usage, and iteration notes in `docs/ops-log.md`

## License

MIT © 2026 Ikuo Watanabe
