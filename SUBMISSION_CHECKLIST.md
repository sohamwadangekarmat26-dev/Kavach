# BharatGen Embeddathon submission checklist

Based on the rules supplied by the participant; check organiser instructions and exact deadline separately.

## Required deliverables
- [x] Original runnable product source code: app.py, engines, data, dictionary resources, theme, launch scripts, dependencies, and tests.
- [x] README.md: purpose, setup, usage, model compliance, data/privacy, limitations, credits.
- [x] EVALUATION.md: short evaluation and limitations; actual supplied V7 fraud and V9 simplification reports in evaluation/.
- [ ] Run current V8 fraud evaluation: TEST_FRAUD_WINDOWS.bat. The launcher collects the results in evaluation/. The archived V7 result is a baseline, not V8 live verification.
- [ ] Open the final dashboard on Windows and check the two tools, both themes, the local API credential setup, and one same-/second-language example. Do not claim untested behavior is verified.
- [x] Credit open-source libraries, public dictionary resources, and AI-assisted development and generated illustrations.
- [x] Code routes all runtime AI inference to BharatGen Param 2. The optional English dictionary service returns lexical data, not a second inference model.
- [ ] Confirm the organiser's rules regarding AI-assisted development and separate dictionary data services.

## Publish and submit
- [ ] Create a repository (e.g., GitHub), upload the contents of this folder, not just screenshots. Never upload API keys, Windows credentials, .env, .cache, or personal messages.
- [ ] Verify that README.md is visible, EVALUATION.md and evaluation/ are accessible, and all source files are present.
- [ ] Submit one accessible repository link through the event's official submission form.
- [ ] Optional: public live demo link. If deploying, supply PARAM_API_KEY using the host's private secret mechanism; never expose it in code. The provided local launcher is not a public demo.
- No in-person product demonstration is required according to the supplied rules.

Suggested title: Kavach — Multilingual Scam Risk Screening and Plain-Language Aid.
Suggested summary: Kavach uses Param 2's shared multilingual embedding space to identify possible manipulation and risk indicators, retrieve simple explanations and verify contextual lexical substitutions, with no other runtime AI model.

## Official submission page requirements checked 17 December 2026
- Deadline: 9 pm IST, 17 December. Team lead fills out form once.
- Required public repository structure: README.md, .env.example, .gitignore listing .env, requirements.txt, src/, evaluation/; extra/ optional.
- Form fields: name, concrete use case, 2–3 line description, intended users, future vision, public repository, languages actually tested, team key (only in official form), solo/team and team name, member names, lead contact, background, participation mode, age, declarations. Techfest IDs when applicable. Demo and presentation optional.
- Top ten teams may demo online to jury; winners announced 22 December.
- Current package follows the requested layout. TEST_FRAUD_WINDOWS.bat collects current test results after successful live execution.
- Official source: https://bharatgen.com/events/embeddathon/submissions/
