# GSD Methodology — Mission Control Rules

> **Get Shit Done**: A spec-driven, context-engineered development methodology.
> 
> These rules enforce disciplined, high-quality autonomous development.

---

## Canonical Rules

**All canonical rules are in [PROJECT_RULES.md](../PROJECT_RULES.md).**

This file provides Gemini-specific integration. For the complete methodology, see PROJECT_RULES.md.

---

## Core Principles

1. **Plan Before You Build** — No code without specification
2. **State Is Sacred** — Every action updates persistent memory
3. **Context Is Limited** — Prevent degradation through hygiene
4. **Verify Empirically** — No "trust me, it works"

---

## Mandatory Session Start & Sync Protocol

**At the start of EVERY task/session in this workspace:**
1. Read `.gsd/STATE.md` first (current phase, last completed action, blockers, and next steps).
2. Read `.gsd/ROADMAP.md` and `.gsd/TODO.md` to confirm what is already done vs. pending.
3. Verify `.gsd/SPEC.md` is `FINALIZED` before writing new implementation code.

**After completing work or making decisions:**
1. Follow the **Versioning & Release Protocol** in `PROJECT_RULES.md` whenever shipping code or Android changes (bump `VERSION`, increment Android `versionCode`, sync `build.gradle.kts`, `build-apk.yml`, `app.py` URL, and `inhencement.md`; skip bumps for docs/GSD-only edits).
2. Update `.gsd/STATE.md` (timestamp, Last Action, proof output, Next Steps).
3. Update `.gsd/ROADMAP.md` / `.gsd/REQUIREMENTS.md` / `.gsd/TODO.md` if any status changed.
4. Log significant architectural choices in `.gsd/DECISIONS.md` and brief session notes in `.gsd/JOURNAL.md`.

---

## Quick Reference

```
Before coding    → Check SPEC.md is FINALIZED
Before file read → Search first, then targeted read
After each task  → Update STATE.md
After 3 failures → State dump + fresh session
Before "Done"    → Empirical proof captured
```

---

## Workflow Integration

These rules integrate with the GSD workflows:

| Workflow | Rules Enforced |
|----------|----------------|
| `/map` | Updates ARCHITECTURE.md, STACK.md |
| `/plan` | Enforces Planning Lock, creates ROADMAP |
| `/execute` | Enforces State Persistence after each task |
| `/verify` | Enforces Empirical Validation |
| `/pause` | Triggers Context Hygiene state dump |
| `/resume` | Loads state from STATE.md |

---

## Gemini-Specific Tips

For Gemini-specific enhancements, see [adapters/GEMINI.md](../adapters/GEMINI.md).

Key recommendations:
- **Flash** for quick iterations and simple edits
- **Pro** for complex planning and analysis
- Large context is available but **search-first** still applies

---

*GSD Methodology adapted for Google Antigravity*
*Canonical rules: [PROJECT_RULES.md](../PROJECT_RULES.md)*
*Source: https://github.com/glittercowboy/get-shit-done*

