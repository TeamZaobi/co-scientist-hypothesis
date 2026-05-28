# Co-Scientist Hypothesis Skill

`co-scientist-hypothesis` is a portable agent skill for multi-agent scientific hypothesis refinement. It adapts the core ideas from Google DeepMind's Co-Scientist work into a skill-driven workflow: generate hypotheses, critique them, rank them through an Elo-style tournament, evolve the strongest candidates, remove near-duplicates, and package the results for a human researcher.

This repository is a skill, not a standalone research agent or Python package. The `SKILL.md` file is the runtime entrypoint; `reference/`, `domains/`, `templates/`, and `scripts/` provide supporting material that the host agent loads only when needed.

## Source Paper

Primary source:

- Gottweis et al., "Accelerating scientific discovery with Co-Scientist", *Nature*, 2026-05-19. DOI: `10.1038/s41586-026-10644-y`

Related sources used for implementation notes:

- arXiv preprint: "Towards an AI co-scientist", `arXiv:2502.18864`
- Google DeepMind blog: `https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/`
- Google Cloud docs: `https://docs.cloud.google.com/gemini/enterprise/docs/co-scientist-and-alphaevolve`

Boundary note: the Nature paper "A multi-agent system for automating scientific discovery" (`10.1038/s41586-026-10652-y`) describes Robin-style autonomous biomedical discovery. It is related, but it is not the source paper for this skill.

## What It Does

The skill implements a structured hypothesis refinement loop:

1. `SCOPE`: parse the research goal, domain, constraints, and iteration budget.
2. `GENERATE`: create a diverse hypothesis pool grounded in literature.
3. `REFLECT`: critique hypotheses for correctness, feasibility, novelty, safety, and weak assumptions.
4. `RANK`: run pairwise comparisons and update Elo-style scores.
5. `EVOLVE`: simplify, combine, mutate, or diverge from strong hypotheses.
6. `PROXIMITY`: remove duplicates and protect novelty.
7. `META-REVIEW`: summarize global patterns and suggest the next research moves.
8. `FEEDBACK`: keep the scientist in the loop.
9. `PACKAGE`: produce a final hypothesis report with lineage and validation ideas.

The deterministic parts of the workflow, such as state validation, tournament bookkeeping, and report generation, live in `scripts/`. Creative scientific reasoning remains in the host agent.

## Multi-Tool Compatibility

The skill is written to be host-neutral and can be projected into multiple agent tools from one editable source.

Recommended source of truth:

```bash
~/.agents/skills/co-scientist-hypothesis
```

Recommended projections:

```bash
~/.claude/skills/co-scientist-hypothesis
~/.codex/skills/co-scientist-hypothesis
~/.gemini/skills/co-scientist-hypothesis
~/.gemini/antigravity/skills/co-scientist-hypothesis
```

If you have `skills-master` installed, use its linker:

```bash
python3 ~/.agents/skills/skills-master/scripts/link_skill.py \
  ~/.agents/skills/co-scientist-hypothesis \
  --targets claude,codex,gemini

python3 ~/.agents/skills/skills-master/scripts/link_skill.py \
  ~/.agents/skills/co-scientist-hypothesis \
  --status
```

Manual projection works too:

```bash
mkdir -p ~/.claude/skills ~/.codex/skills ~/.gemini/skills ~/.gemini/antigravity/skills
ln -sfn ~/.agents/skills/co-scientist-hypothesis ~/.claude/skills/co-scientist-hypothesis
ln -sfn ~/.agents/skills/co-scientist-hypothesis ~/.codex/skills/co-scientist-hypothesis
ln -sfn ~/.agents/skills/co-scientist-hypothesis ~/.gemini/skills/co-scientist-hypothesis
ln -sfn ~/.agents/skills/co-scientist-hypothesis ~/.gemini/antigravity/skills/co-scientist-hypothesis
```

Keep only one editable copy. Host-specific directories should contain symlinks or generated projections, not separate forks.

## Installation

Clone or copy this directory into your canonical skills folder:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/TeamZaobi/co-scientist-hypothesis.git \
  ~/.agents/skills/co-scientist-hypothesis
```

Then project it to the host tools you use, as shown above.

After installation, open a fresh host session or reload skills if your host caches skill discovery.

## Quick Start

Example prompts:

```text
Use the Co-Scientist method to refine hypotheses for this research question:
Why do some timeline-structured disease prompts improve diagnostic reasoning in large language models?
```

```text
帮我用 Co-Scientist 式假设锦标赛锤炼这个问题：
疾病时间轴重映射在什么条件下改善大模型诊断推理？
```

Optional configuration:

```yaml
research_goal: "..."
seed_ideas: []
domain: "general"
initial_hypotheses: 15
max_iterations: 4
top_k_evolve: 5
feedback_mode: "interactive"
output_format: "markdown"
language: "zh"
```

## Domain Profiles

Domain-specific behavior lives in `domains/`:

```text
domains/
├── _template.yaml
├── biomedical.yaml
└── cs-ml.yaml
```

To adapt the skill to a new field, copy `domains/_template.yaml` and define:

- literature sources and search strategy
- evaluation dimensions and weights
- domain-specific evolution strategies
- required hypothesis fields
- common failure modes and safety constraints
- extra report sections

The engine stays the same. Domain files change how the agents search, critique, rank, and report within a field.

## Repository Layout

```text
co-scientist-hypothesis/
├── SKILL.md
├── README.md
├── domains/
│   ├── GUIDE.md
│   ├── _template.yaml
│   ├── biomedical.yaml
│   └── cs-ml.yaml
├── reference/
│   ├── agent-roles.md
│   ├── workflow.md
│   ├── elo-tournament.md
│   ├── state-schema.md
│   ├── literature-grounding.md
│   ├── test-time-compute.md
│   ├── scientist-in-the-loop.md
│   ├── paper-source-map.md
│   └── paper-validations.md
├── scripts/
│   ├── state_manager.py
│   ├── tournament.py
│   ├── validate_hypothesis.py
│   └── generate_report.py
├── templates/
│   └── hypothesis-report.md
└── examples/
    ├── dcsm-example.md
    └── liver-fibrosis-example.md
```

## Script Utilities

Run scripts from the skill root:

```bash
cd ~/.agents/skills/co-scientist-hypothesis

python3 scripts/state_manager.py init --goal "your research goal" --domain general
python3 scripts/state_manager.py status
python3 scripts/state_manager.py validate

python3 scripts/tournament.py generate-matchups
python3 scripts/tournament.py summary

python3 scripts/validate_hypothesis.py --all
python3 scripts/generate_report.py --top-n 5 --format markdown
```

These scripts are guardrails. They do not replace the reasoning agent; they keep state, scoring, validation, and report formatting from drifting.

## Validation

Basic local checks:

```bash
python3 -m py_compile scripts/*.py

python3 ~/.agents/skills/skills-master/scripts/link_skill.py \
  ~/.agents/skills/co-scientist-hypothesis \
  --status
```

If `skills-master` is unavailable, manually inspect the symlinks and confirm your host can discover `SKILL.md`.

## Limits

- The skill generates and ranks hypotheses; it does not prove them.
- Elo scores are relative ranking signals, not truth estimates.
- Literature grounding depends on the host's available search tools and the user's supplied sources.
- Scientific, clinical, legal, and safety-sensitive outputs require expert review.
- The skill does not perform autonomous wet-lab execution or clinical decision-making.

## License

Apache-2.0. See `LICENSE`.

## Contributing

Good contributions usually fall into one of these categories:

- a new domain profile under `domains/`
- a better reference note tied to a cited source
- a deterministic script improvement with a small validation command
- a clearer example that demonstrates the workflow without bloating `SKILL.md`

Keep `SKILL.md` compact. Put long background, source mapping, schemas, and examples in the supporting folders.
