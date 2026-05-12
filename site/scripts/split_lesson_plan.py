#!/usr/bin/env python3
"""Split LESSON_PLAN.md into per-module MDX files for Astro Starlight.

Outputs into site/src/content/docs/. Adds:
- frontmatter (title, description)
- data-module wrapper for module pages (drives the progress bar)
- data-progress="..." on each Easy/Intermediate/Hard exercise (checkbox)
"""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "LESSON_PLAN.md"
OUT = ROOT / "site" / "src" / "content" / "docs"


# ---------------------------------------------------------------------------
# Acronyms — single source of truth. Drives both the in-page hover tooltips
# and the auto-generated /glossary/ page.
# Add new acronyms here; re-run split_lesson_plan.py.
# ---------------------------------------------------------------------------
ACRONYMS: dict[str, str] = {
    # Course / textbook references
    "AIMA":   "Artificial Intelligence: A Modern Approach (Russell & Norvig, 4th ed.)",
    "APL":    "Acting, Planning, and Learning (Ghallab, Nau, Traverso, 2024)",
    # Search and classical planning
    "PDDL":   "Planning Domain Definition Language",
    "HDDL":   "Hierarchical Domain Definition Language (HTN extension of PDDL)",
    "STRIPS": "Stanford Research Institute Problem Solver (the original action representation)",
    "BFS":    "Breadth-First Search",
    "DFS":    "Depth-First Search",
    "DAG":    "Directed Acyclic Graph",
    "POP":    "Partial-Order Planning",
    "FF":     "Fast-Forward planner (Hoffmann & Nebel, 2001)",
    "hFF":    "FF heuristic — count of actions in the relaxed plan",
    "ENHSP":  "Expressive Numeric Heuristic Search Planner",
    # HTN
    "HTN":    "Hierarchical Task Network",
    "TFD":    "Total-order Forward Decomposition (HTN algorithm)",
    "PFD":    "Partial-order Forward Decomposition (HTN algorithm)",
    # Behavior trees
    "BT":     "Behavior Tree",
    "FSM":    "Finite-State Machine",
    # Probabilistic and RL
    "MDP":    "Markov Decision Process",
    "POMDP":  "Partially Observable Markov Decision Process",
    "RL":     "Reinforcement Learning",
    "DQN":    "Deep Q-Network",
    "MCTS":   "Monte Carlo Tree Search",
    "UCT":    "Upper Confidence bound for Trees (MCTS variant)",
    "UCB1":   "Upper Confidence Bound 1 (bandit policy)",
    "DBN":    "Dynamic Bayesian Network",
    "PPO":    "Proximal Policy Optimization",
    "TD":     "Temporal Difference (RL update class)",
    "SARSA":  "State-Action-Reward-State-Action — on-policy TD control",
    "POMCP":  "Partially Observable Monte Carlo Planning",
    # Action-model learning
    "LOCM":   "Learning Object-Centered Models (action-schema learner)",
    "ARMS":   "Action-Relation Modelling System (action-schema learner)",
    # Refinement and temporal
    "RAE":    "Refinement Acting Engine (APL)",
    "UPOM":   "UCT-based Planner via Operational Models (APL)",
    "STN":    "Simple Temporal Network",
    "STNU":   "Simple Temporal Network with Uncertainty",
    "DC":     "Dynamic Controllability (STNU property)",
    "BDD":    "Binary Decision Diagram",
    # Motion and robotics
    "PRM":    "Probabilistic Roadmap (motion planner)",
    "RRT":    "Rapidly-exploring Random Tree (motion planner)",
    "TAMP":   "Task and Motion Planning",
    "DOF":    "Degrees of Freedom",
    "IK":     "Inverse Kinematics",
    # Math and complexity
    "NP":      "Nondeterministic Polynomial-time (complexity class)",
    "PSPACE":  "Polynomial Space (complexity class)",
    "EXPTIME": "Exponential Time (complexity class)",
    "MSE":     "Mean Squared Error",
    "LP":      "Linear Programming",
    "DP":      "Dynamic Programming",
    # Defense framing
    "FOB":    "Forward Operating Base",
    "EOD":    "Explosive Ordnance Disposal",
    "ISR":    "Intelligence, Surveillance, and Reconnaissance",
    "OPORD":  "Operations Order",
    "UAV":    "Unmanned Aerial Vehicle",
    "UGV":    "Unmanned Ground Vehicle",
    "TOT":    "Time on Target",
    "C2":     "Command and Control",
    "GPS":    "Global Positioning System",
    "EW":     "Electronic Warfare",
    # Venues and citations
    "AAAI":   "Association for the Advancement of Artificial Intelligence (conference and publisher)",
    "ICAPS":  "International Conference on Automated Planning and Scheduling",
    "JAIR":   "Journal of Artificial Intelligence Research",
    "AIJ":    "Artificial Intelligence Journal (Elsevier)",
    "KER":    "Knowledge Engineering Review (Cambridge)",
    "IPC":    "International Planning Competition",
    "SSC":    "Systems Science and Cybernetics (IEEE Transactions on)",
    # Tools and data
    "PEAS":   "Performance, Environment, Actuators, Sensors (AIMA agent-design framework)",
    "CSV":    "Comma-Separated Values",
    "DOT":    "Graphviz DOT graph description language",
    "LLM":    "Large Language Model",
    "NL":     "Natural Language",
    "API":    "Application Programming Interface",
    "ROS":    "Robot Operating System",
    "ROS2":   "Robot Operating System 2",
}


def _build_abbr_pattern() -> re.Pattern[str]:
    keys = sorted(ACRONYMS.keys(), key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(re.escape(k) for k in keys) + r")\b")


ABBR_PATTERN = _build_abbr_pattern()


def _escape_attr(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace('"', "&quot;")
         .replace("<", "&lt;")
    )


def _abbr_replace(m: re.Match[str]) -> str:
    acronym = m.group(0)
    return f'<abbr title="{_escape_attr(ACRONYMS[acronym])}">{acronym}</abbr>'


def _wrap_abbr_in_segment(text: str) -> str:
    """Wrap acronyms in a piece of text, skipping anything inside HTML tags
    or inside an existing <abbr>…</abbr>."""
    pieces = re.split(r"(<[^>]+>)", text)
    in_abbr = False
    for i, piece in enumerate(pieces):
        if piece.startswith("<"):
            lower = piece.lower()
            if lower.startswith("<abbr"):
                in_abbr = True
            elif lower.startswith("</abbr"):
                in_abbr = False
            continue
        if not in_abbr:
            pieces[i] = ABBR_PATTERN.sub(_abbr_replace, piece)
    return "".join(pieces)


def wrap_abbr(body: str) -> str:
    """Wrap recognized acronyms in <abbr title="…">…</abbr> for hover tooltips.
    Skips fenced code blocks and inline code (backtick) spans."""
    out_lines: list[str] = []
    in_code = False
    for line in body.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            out_lines.append(line)
            continue
        if in_code:
            out_lines.append(line)
            continue
        parts = line.split("`")
        for i in range(0, len(parts), 2):  # even indices = outside backticks
            parts[i] = _wrap_abbr_in_segment(parts[i])
        out_lines.append("`".join(parts))
    return "\n".join(out_lines)

# (slug, title, description, optional starts-with-text-to-match-in-heading)
# Order matches LESSON_PLAN.md.
MODULES = [
    ("q1/module-0", "Module 0 — Course Foundations",
     "Actor architecture, environment taxonomy, math prereqs.",
     "### Module 0:"),
    ("q1/module-1", "Module 1 — Deterministic Planning",
     "STRIPS, PDDL, A*, h+, regression, plan-space planning, action-schema learning.",
     "### Module 1:"),
    ("q2/module-2", "Module 2 — Hierarchical Task Networks",
     "TFD, PFD, reactive HTN execution, learning HTN methods.",
     "### Module 2:"),
    ("q2/module-3", "Module 3 — Probabilistic Models & Reinforcement Learning",
     "MDPs, POMDPs, value/policy iteration, Q-learning, UCT, DQN, REINFORCE.",
     "### Module 3:"),
    ("q2/module-4a", "Module 4A — Behavior Trees: Foundations",
     "BT semantics, tick engine, memory nodes, design patterns, formal model.",
     "### Module 4A:"),
    ("q3/module-4b", "Module 4B — Behavior Trees: Synthesis & Planning",
     "Backchained BT synthesis; converting nondeterministic policies to BTs.",
     "### Module 4B:"),
    ("q3/module-5", "Module 5 — Nondeterministic Models",
     "Strong/weak/strong-cyclic solutions, AND/OR search, BDD-based planning.",
     "### Module 5:"),
    ("q3/module-6", "Module 6 — Hierarchical Refinement",
     "RAE acting engine and UPOM lookahead.",
     "### Module 6:"),
    ("q3/module-7", "Module 7 — Temporal Models",
     "STN consistency, STNU dynamic controllability, PDDL 2.1 temporal planning.",
     "### Module 7:"),
    ("q4/module-8", "Module 8 — Motion, Manipulation & Robotics",
     "C-space, PRM, RRT, RRT*, PDDLStream TAMP.",
     "### Module 8:"),
    ("q4/module-9", "Module 9 — LLMs, Perception & Goal Reasoning",
     "LLM+PDDL pipeline, plan monitoring, anomaly detection.",
     "### Module 9:"),
]


def read_lesson_plan() -> str:
    return SRC.read_text(encoding="utf-8")


def slice_module(text: str, heading_marker: str, next_marker: str | None) -> str:
    """Return the section starting at heading_marker up to (but excluding) next_marker."""
    start = text.find(heading_marker)
    if start == -1:
        raise ValueError(f"Heading marker not found: {heading_marker!r}")
    if next_marker:
        end = text.find(next_marker, start + len(heading_marker))
        if end == -1:
            end = len(text)
    else:
        end = len(text)
    return text[start:end]


def slice_overview(text: str) -> str:
    """Top of the document up to first '## Quarter'."""
    end = text.find("## Quarter 1")
    return text[:end].rstrip()


def slice_quarter_intro(text: str, quarter_num: int) -> str:
    """The text between '## Quarter N' and the first '### Module' that follows."""
    qmark = f"## Quarter {quarter_num}"
    start = text.find(qmark)
    if start == -1:
        return ""
    rest = text[start:]
    mod_start = rest.find("### Module")
    if mod_start == -1:
        mod_start = len(rest)
    return rest[:mod_start].rstrip()


def tail_after_modules(text: str) -> str:
    """Everything from the Year Capstone marker onward."""
    marker = "### Week 52: Year Capstone Integration"
    idx = text.find(marker)
    return text[idx:] if idx != -1 else ""


# ---- transformations ----

EXERCISE_RE = re.compile(
    r"^(- \*\*(Easy|Intermediate|Hard)(?: \([^)]+\))?:\*\*) (.+)$",
    flags=re.MULTILINE,
)


def tag_exercises(body: str, module_slug: str) -> str:
    """Wrap each Easy/Intermediate/Hard bullet with a span carrying data-progress."""
    counters = {"Easy": 0, "Intermediate": 0, "Hard": 0}

    def repl(match: re.Match[str]) -> str:
        prefix, level, rest = match.group(1), match.group(2), match.group(3)
        counters[level] += 1
        key = f"{module_slug}-{level.lower()}-{counters[level]}"
        # Put the span on the bullet content so the checkbox lives inside the <li>.
        return f"- <span data-progress=\"{key}\">{prefix[2:]} {rest}</span>"

    return EXERCISE_RE.sub(repl, body)


def escape_mdx_braces(body: str) -> str:
    """Escape `{` and `}` in prose so MDX doesn't try to parse them as JSX
    expressions. Leaves fenced code blocks (```...```) untouched."""
    out_lines: list[str] = []
    in_code = False
    fence_re = re.compile(r"^```")
    for line in body.splitlines():
        if fence_re.match(line):
            in_code = not in_code
            out_lines.append(line)
            continue
        if in_code:
            out_lines.append(line)
            continue
        # Prose: escape braces, but NOT inside backtick-spans (those are inline code).
        rebuilt = []
        in_inline_code = False
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "`":
                in_inline_code = not in_inline_code
                rebuilt.append(ch)
            elif not in_inline_code and ch in "{}":
                rebuilt.append("\\" + ch)
            else:
                rebuilt.append(ch)
            i += 1
        out_lines.append("".join(rebuilt))
    return "\n".join(out_lines)


def fix_horizontal_rules(body: str) -> str:
    """Remove the trailing '---' separators that were part of the monolithic doc."""
    lines = body.splitlines()
    # Trim leading/trailing blank or '---' lines
    while lines and lines[0].strip() in ("", "---"):
        lines.pop(0)
    while lines and lines[-1].strip() in ("", "---"):
        lines.pop()
    return "\n".join(lines)


def demote_headings(body: str) -> str:
    """Module sections in the source range from level 3 (###) to level 6 (######).
    On a dedicated page, demote each by one (page title comes from frontmatter)."""
    out = []
    in_code = False
    for line in body.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        if line.startswith("###### "):
            out.append("##### " + line[7:])
        elif line.startswith("##### "):
            out.append("#### " + line[6:])
        elif line.startswith("#### "):
            out.append("### " + line[5:])
        elif line.startswith("### "):
            out.append("## " + line[4:])
        else:
            out.append(line)
    return "\n".join(out)


def write_mdx(rel_path: str, title: str, description: str, body: str,
              wrap_module_slug: str | None = None) -> None:
    out_path = OUT / f"{rel_path}.mdx"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Escape any frontmatter-conflicting characters
    safe_title = title.replace('"', '\\"')
    safe_desc = description.replace('"', '\\"')

    frontmatter = (
        "---\n"
        f"title: \"{safe_title}\"\n"
        f"description: \"{safe_desc}\"\n"
        "---\n\n"
    )

    body = wrap_abbr(body)
    body = escape_mdx_braces(body)

    if wrap_module_slug:
        body = (
            f"<div data-module=\"{wrap_module_slug}\">\n\n"
            f"{body}\n\n"
            f"</div>\n"
        )

    out_path.write_text(frontmatter + body, encoding="utf-8")
    print(f"  wrote {out_path.relative_to(ROOT)}")


FOUNDATIONS_BODY = """## Foundational concepts

These terms are introduced in Module 0 (Course Foundations) and used in every later module. The Acronyms table follows below.

**Atom (ground atom).** A predicate symbol applied to ground (constant) arguments — for example `at(truck, depot)`. The atomic unit of state in classical planning.

**Predicate.** A relation symbol with a fixed arity — e.g. `at(?x, ?l)` is a binary predicate. Instantiating with constants produces an atom.

**Fluent.** An atom whose truth value can change over time. In PDDL, anything declared in the `:predicates` section is a fluent. Atoms that never change (e.g. `road(A, B)`) are *static*.

**State.** The set of atoms that hold at a given moment. The closed-world assumption means any atom not in the state is false.

**Ground (verb / adjective).** To "ground" an action schema is to instantiate its parameters with constants. A *ground action* has no free variables.

**Action schema.** A lifted operator with parameters and a precondition / add / delete triple: `<name(params), precond, add, del>`. Grounding produces concrete actions.

**Plan.** A finite sequence of ground actions (or a partial order, in plan-space planning) intended to transform an initial state into a goal-satisfying state.

**Goal.** A set of atoms (or a logical formula over atoms) that must hold at termination.

**Domain.** The static description: types, predicates, and action schemas. The same domain admits many problems.

**Problem (instance).** A domain plus an initial state plus a goal — the unit a planner solves.

**Heuristic.** A function `h : S -> reals` estimating cost-to-go from a state to the goal. *Admissible* iff `h(s) <= h*(s)` everywhere; *consistent* iff `h(s) <= c(s, a, s') + h(s')` along every transition.

**Trajectory / trace.** A sequence `(s0, a0, s1, a1, ..., sn)` of alternating states and actions — typically the unit of observation for learning methods.

**Episode.** In RL, a trajectory that ends at a terminal state. Many algorithms accumulate experience over many episodes.

**Policy.** A function pi : S -> A (deterministic) or pi : S × A -> [0,1] (stochastic) that prescribes an action for each state.

**Value function.** `V_pi(s)` is the expected cumulative discounted reward from `s` under policy `pi`. `V*(s) = max over pi of V_pi(s)`.

"""


def write_glossary() -> None:
    rows = "\n".join(
        f"| `{k}` | {v} |"
        for k, v in sorted(ACRONYMS.items())
    )
    table = (
        "## Acronyms\n\n"
        "Hover any acronym in the body of a module page to see the same definition as a tooltip.\n\n"
        "| Acronym | Meaning |\n|---|---|\n"
        + rows
        + "\n"
    )
    body = FOUNDATIONS_BODY + "\n" + table
    write_mdx(
        "glossary",
        "Glossary",
        "Acronyms and foundational planning terms used throughout the course.",
        body,
    )


def main() -> None:
    text = read_lesson_plan()

    # -- Index page (overview)
    overview = slice_overview(text)
    overview_body = fix_horizontal_rules(overview)
    # Drop the H1 since Starlight uses frontmatter title
    overview_body = re.sub(r"^# .+\n", "", overview_body, count=1)

    # Extract the Reference Library section first so we can both (a) put it on a
    # dedicated /references page and (b) replace it on the index with a one-line
    # pointer.
    ref_match = re.search(
        r"## Reference Library.*?(?=\n## )", overview_body, re.DOTALL
    )
    overview_for_index = overview_body
    if ref_match:
        overview_for_index = overview_body.replace(
            ref_match.group(0),
            "This course was derived from multiple sources — primary textbook, "
            "accessible supplement, and selected papers and surveys. "
            "See the [References](/references/) section for the full list.",
        )
        # Also drop any leading/trailing horizontal-rule artifacts the swap left behind
        overview_for_index = re.sub(r"\n---\n\n(?=This course was derived)", "\n", overview_for_index)
        overview_for_index = re.sub(r"(See the \[References\][^\n]*\n)\n---\n", r"\1\n", overview_for_index)

    write_mdx(
        "index",
        "Automated Planning & Acting — Course",
        "Self-guided year-long course on automated planning and acting using Ghallab/Nau/Traverso APL + AIMA.",
        overview_for_index,
    )

    if ref_match:
        refs_body = ref_match.group(0)
        write_mdx(
            "references",
            "Reference Library",
            "Downloaded textbooks, papers, and the lecture slides that accompany the APL textbook.",
            refs_body
            + "\n\n## Lecture Slides (aligned with APL chapters)\n\n"
            "The lecture slides distributed with the APL textbook are also under `references/`:\n\n"
            "- [chap1.pdf](/refs/chap1.pdf) — Introduction\n"
            "- [chap2.pdf](/refs/chap2.pdf) — Deterministic Representation and Acting\n"
            "- [chap3 sec1,2.pdf](/refs/chap3%20sec1%2C2.pdf), "
            "[chap3 sec3,4.pdf](/refs/chap3%20sec3%2C4.pdf) — Planning with Deterministic Models\n"
            "- [chap4.pdf](/refs/chap4.pdf) — Learning Deterministic Models\n"
            "- [chap5.pdf](/refs/chap5.pdf), [chap6.pdf](/refs/chap6.pdf) — HTN Representation, Planning, Acting\n"
            "- [chap8.pdf](/refs/chap8.pdf), [chap9.pdf](/refs/chap9.pdf), [chap10.pdf](/refs/chap10.pdf) — Probabilistic Models & RL\n"
            "- [chap11.pdf](/refs/chap11.pdf), [chap12.pdf](/refs/chap12.pdf) — Nondeterministic Models\n"
            "- [chap14.pdf](/refs/chap14.pdf), [chap15-16.pdf](/refs/chap15-16.pdf) — Hierarchical Refinement\n"
            "- [chap17-18.pdf](/refs/chap17-18.pdf) — Temporal Models\n",
        )

    # -- Quarter overview pages
    for q in (1, 2, 3, 4):
        intro = slice_quarter_intro(text, q)
        intro = fix_horizontal_rules(intro)
        # Demote `## Quarter N` to a page heading by dropping the heading altogether
        intro = re.sub(r"^## Quarter \d+.*?\n", "", intro, count=1)
        write_mdx(
            f"q{q}/index",
            f"Quarter {q}",
            f"Quarter {q} overview: weeks, modules, and capstone project.",
            intro,
        )

    # -- Module pages
    # Build a list of all module-start strings + a sentinel for the end
    module_markers = [m[3] for m in MODULES]
    module_markers.append("### Week 52:")  # sentinel: year capstone

    for i, (slug, title, desc, marker) in enumerate(MODULES):
        next_marker = module_markers[i + 1] if i + 1 < len(module_markers) else None
        body = slice_module(text, marker, next_marker)
        body = fix_horizontal_rules(body)
        body = demote_headings(body)
        # Drop the now-redundant heading line at the top of the module
        body = re.sub(r"^## Module .+?\n", "", body, count=1)
        # Tag exercises with progress markers, keyed by module slug
        module_key = slug.split("/")[-1]  # e.g. "module-0"
        body = tag_exercises(body, module_key)
        write_mdx(slug, title, desc, body, wrap_module_slug=module_key)

    # -- Glossary page (auto-generated from ACRONYMS dict)
    write_glossary()

    # -- Year capstone page
    capstone = tail_after_modules(text)
    capstone = fix_horizontal_rules(capstone)
    capstone = demote_headings(capstone)
    capstone = re.sub(r"^## Week 52:.*?\n", "", capstone, count=1)
    write_mdx(
        "q4/capstone",
        "Year Capstone — Full TAMP System",
        "Final integration project across all modules.",
        capstone,
        wrap_module_slug="year-capstone",
    )

    print("done")


if __name__ == "__main__":
    main()
