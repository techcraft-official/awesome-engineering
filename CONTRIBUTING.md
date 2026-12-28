# Contributing to Awesome Engineering

**Awesome Engineering** follows one simple rule: **curation over dumping**.

This directory intentionally keeps a tight, high-signal collection of repositories that help engineers understand *how systems behave under real workloads*, *where trade-offs hide*, and *where to actually start reading* without drowning in links.

## What belongs here

- Battle-tested guides, reference architectures, internals labs, post-mortems, checklists, or production-grade sample codebases.
- Actively maintained or timeless foundational references across our **8 core pillars**:
  1. System Design & Architecture
  2. Database Internals, Caching & Data
  3. Backend, API Design & Security
  4. Production Reliability, SRE & Testing
  5. DevOps, Cloud, Kubernetes & Linux
  6. Clean Code, Patterns & Language Internals
  7. CS Fundamentals, Roadmaps & Leadership
  8. AI Engineering, LLMs & Agents

## What does not belong here

- Promotional dumps of newly launched personal tools with no real-world adoption or learning depth.
- Bare links with copied GitHub descriptions and no guidance on *where to start*.
- Abandoned forks or duplicate wrappers around already-listed upstream repositories.

## How to propose a repository

Open an **Issue** (or edit `data/repos.json` and open a **Pull Request**) with:

1. **Repository:** `owner/repo` and canonical `https://github.com/owner/repo` URL (no tracking query params).
2. **Pillar:** Which of the 8 pillars fits best.
3. **Why it matters (1-2 sentences):** The concrete engineering problem or mental model it unlocks — written in your own words.
4. **Start here:** The exact folder, chapter, or document a reader should open first so they do not get overwhelmed.
5. **Production thought experiment (optional):** One realistic constraint change or failure scenario that tests whether the reader truly understood the material.

## Rebuilding locally

After updating `data/repos.json`:

```bash
python3 scripts/build_directory.py
```

This regenerates `README.md` and `docs/index.html` from a single source of truth (`data/repos.json`) using Python's standard library only.
