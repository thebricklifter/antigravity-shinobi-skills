# Ninja Scroll: Dynamic Directory Template & Classification Rubric

## 1. Live YAML-to-Lifecycle Classification Rubric

Classify each skill returned by `scripts/scan_skills.py` (`name`, `trigger`, `scopes`, `path`, `summary`, `description`) dynamically from its live YAML `description`—never from a hardcoded static list:

| Lifecycle Group | Classification Signals in Live YAML `description` |
| :--- | :--- |
| **0. Orchestration & Discovery** | End-to-end project/mission orchestrator, multi-stage pipeline runner, live skill directory, YAML frontmatter scanner, or command router |
| **I. Product, Recon, Mentorship & Planning** | Design/scenario interview, Socratic product sparring, web/technical reconnaissance, live-codebase mentorship/teaching, or strategic architectural / DAG planning |
| **II. Parallel Execution, Self-Training, Debug & Launch** | Horizontal multi-agent parallelization, iterative grader/self-training loops, autonomous root-cause debugging, surgical micro-fixes/punch-lists, or localhost port launching |
| **III. Progress, Visual QA, Theming & Verification** | Periodic status/milestone percentage auditing, multimodal screenshot/UI polish, cognitive-load decluttering/aesthetic theming, or proctored functional/chaos/latency verification |
| **IV. Integrity, Risk Patching, Export & Release** | Anti-reward-hacking / transcript integrity auditing, system/security/cost risk analysis & patching, Desktop deliverable export, or release notes / Git sanitization / GitHub push |
| **V. Specialized / Manual** | Domain-specific workflows (e.g., documents, spreadsheets, science, enterprise operations) or skills marked *"manual skill"* / *"Invoke ONLY when the user manually triggers..."* |

---

## 2. Dynamic Master Ninja Scroll Output Template

Populate every count, `[**<Skill Name>**](file:///...)` link, `/<skill-name>` trigger, scope badge, symptom row, and capability summary strictly from live `scan_skills.py` JSON output (plus any reconciled `<skills>` entries when `~/.gemini/config/skills` is in `restricted_roots`). Omit any empty group (such as Section V when no specialized/manual skills are installed).

```markdown
> **🎯 Recommended Skill:** `/<best-matching-skill-name>` — <1-sentence reason derived from live YAML description> *(Include this callout ONLY when the user asked which skill to run for a specific task or symptom.)*

# 📜 The Master Ninja Scroll

**Installed Custom Skills:** `[N]` Live-Verified Skills | **Scanned Scopes:** `[Workspace .agents/skills/ | Global ~/.gemini/config/skills/]`

---

### 🧭 10-Second Decision Compass ("Which Skill Should I Run Right Now?")

| Current Symptom / Engineering Need | Trigger | Why This Skill Fits |
| :--- | :--- | :--- |
| <Concrete user situation / symptom extracted from skill 1's live `description`> | `/<skill-name-1>` | <1-line capability & differentiator from live `description`> |
| <Concrete user situation / symptom extracted from skill 2's live `description`> | `/<skill-name-2>` | <1-line capability & differentiator from live `description`> |
| <...1 dynamic row per active workflow skill discovered on disk...> | `/<skill-name-k>` | <1-line capability & differentiator from live `description`> |

---

### 👑 0. Orchestration & Discovery
| Skill | Trigger | Scope | Role & Core Capability | When to Use |
| :--- | :--- | :--- | :--- | :--- |
| [**<Skill Name>**](file:///absolute/path/to/<skill-name>/SKILL.md) | `/<skill-name>` | `<workspace\|global>` | <Concise role from live `summary`> | <Trigger conditions & fast-path flags from live `description`> |

---

### 🧠 I. Product, Recon, Mentorship & Planning
| Skill | Trigger | Scope | Role & Core Capability | When to Use |
| :--- | :--- | :--- | :--- | :--- |
| [**<Skill Name>**](file:///absolute/path/to/<skill-name>/SKILL.md) | `/<skill-name>` | `<workspace\|global>` | <Concise role from live `summary`> | <Trigger conditions from live `description`> |

---

### ⚡ II. Parallel Execution, Self-Training, Debug & Launch
| Skill | Trigger | Scope | Role & Core Capability | When to Use |
| :--- | :--- | :--- | :--- | :--- |
| [**<Skill Name>**](file:///absolute/path/to/<skill-name>/SKILL.md) | `/<skill-name>` | `<workspace\|global>` | <Concise role from live `summary`> | <Trigger conditions from live `description`> |

---

### ✨ III. Progress, Visual QA, Theming & Verification
| Skill | Trigger | Scope | Role & Core Capability | When to Use |
| :--- | :--- | :--- | :--- | :--- |
| [**<Skill Name>**](file:///absolute/path/to/<skill-name>/SKILL.md) | `/<skill-name>` | `<workspace\|global>` | <Concise role from live `summary`> | <Trigger conditions & flags from live `description`> |

---

### 🛡️ IV. Integrity, Risk Patching, Export & Release
| Skill | Trigger | Scope | Role & Core Capability | When to Use |
| :--- | :--- | :--- | :--- | :--- |
| [**<Skill Name>**](file:///absolute/path/to/<skill-name>/SKILL.md) | `/<skill-name>` | `<workspace\|global>` | <Concise role from live `summary`> | <Trigger conditions from live `description`> |

---

### 🧰 V. Specialized / Manual *(Render ONLY if specialized or manual-only custom skills are discovered on disk)*
| Skill | Trigger | Scope | Role & Core Capability | Manual Invocation Rule |
| :--- | :--- | :--- | :--- | :--- |
| [**<Skill Name>**](file:///absolute/path/to/<skill-name>/SKILL.md) | `/<skill-name>` | `<workspace\|global>` | <Concise role from live `summary`> | <Exact manual-only trigger boundary from live `description`> |

---

### 🔄 Installed Workflow Lifecycle
`/<orchestrator-skill>` → `/<product-or-planning-skills>` → `/<execution-debug-launch-skills>` → `/<progress-ui-verification-skills>` → `/<integrity-risk-release-skills>`
*(Assembled dynamically from installed custom skills using plain Unicode `→`.)*
```
