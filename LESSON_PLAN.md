# Automated Planning and Acting — Self-Guided Year-Long Course

**Audience:** Engineering manager leading a Task Planning team at a defensetech startup. Production system uses behavior trees for single-agent execution. Overlap with a Behavior Planning team. Python fluent; frameworks acceptable with pseudocode for all core algorithms.

---

## Reference Library (`references/`)

| File | Source | Notes |
|---|---|---|
| `apl.pdf` | Ghallab, Nau, Traverso — *Acting, Planning, and Learning* (Cambridge 2024) | Primary text |
| `Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf` | Russell & Norvig — *AIMA 4e* (Pearson 2021) | Accessible supplement |
| `sutton_barto_rl_2020.pdf` | Sutton & Barto — *Reinforcement Learning: An Introduction* 2e (free) | Module 5 primary |
| `lavalle_planning_algorithms.pdf` | LaValle — *Planning Algorithms* (Cambridge, free) | Module 8 primary |
| `colledanchise_ogren_behavior_trees.pdf` | Colledanchise & Ögren — BT intro paper (arXiv 1709.00084) | Module 4B primary |
| `garrett2020_pddlstream.pdf` | Garrett et al. — *PDDLStream* (arXiv 1802.08705) | Module 8 TAMP |
| `llmplus_planning_survey.pdf` | Survey: LLMs for planning (arXiv 2302.01560) | Module 9 |

**Not freely available (recommend purchasing):**
- Puterman, *Markov Decision Processes* (Wiley, 1994) — rigorous MDP theory; most relevant for Module 5 proofs

---

## Course Architecture

The course spans **four quarters (~13 weeks each)**. Each module follows three sections that build incrementally:

1. **Introduction** — mathematical foundations, taxonomy, nomenclature, motivating examples (including defense/robotics)
2. **Methods** — algorithms with full pseudocode, complexity analysis, proofs of key properties
3. **Applications** — exercises at three levels + a project; the most thorough section

Each quarter ends with a **capstone project** that is cumulative — Q2 builds on Q1's code, Q3 on Q2's, etc.

---

## Quarter 1 (Weeks 1–13): Foundations & Classical Planning

**Capstone Q1:** A PDDL-based task planner for a simplified defense logistics scenario (supply depot → forward operating base), solved with forward A* using a learned heuristic.

---

### Module 0: Course Foundations (Weeks 1–2)
*APL Ch 1 · AIMA Ch 1–2*

#### 1. Introduction

##### What problems does this module solve?

Before any specific planning algorithm makes sense, you need a shared vocabulary for talking about *actors*, *environments*, *states*, and *actions* — and a feel for which family of methods applies to which kind of problem. This module is the foundation layer: it doesn't solve a specific operational problem, but it sets up everything the rest of the course builds on.

The aim is to be able to look at a new operational problem (an autonomous resupply drone, a multi-vehicle convoy, a UGV maintenance schedule) and confidently answer:
- What kind of environment is this? (observability, determinism, dynamism, discreteness, agent count)
- What are the relevant states and actions?
- Which family of methods in this course applies?
- What can I model precisely, and what should be approximated?

##### How the methods are organized

This module is foundations rather than methods. The "methods" section here covers the formal machinery used by every later module:

```
Foundations
├── Actor model & architecture (acting, planning, learning loop)
├── Environment taxonomy (the AIMA dimensions)
├── State-transition systems Σ = ⟨S, A, E, γ⟩
├── Foundational logic (atoms, predicates, fluents, ground actions, plans)
└── Graph search (BFS, DFS, complexity primitives)
```

##### Nomenclature

| Term | Symbol | Meaning |
|---|---|---|
| State | `s` | Configuration of the world at a point in time |
| Action | `a` | Operator the actor can apply |
| Plan | `π` | A sequence (or partial order) of actions |
| Policy | `π` (overloaded) | A function from states to actions (used in MDPs/RL) |
| Goal | `G` | Atoms or states the actor is trying to reach |
| Horizon | `H` | Number of steps the actor plans ahead |
| Reward | `r` | Scalar feedback used in RL / MDPs |
| Transition | `γ(s, a)` | The successor state(s) of applying `a` in `s` |
| Atom | (none) | A predicate applied to ground arguments — the unit of state |
| Predicate | `p(?x, ?y, …)` | A relation symbol with parameters |
| Fluent | (none) | An atom whose truth value can change over time |

These terms are *also* in the [Glossary](/glossary/) with longer explanations.

##### Math prerequisites
- Set operations (∪, ∩, \\, ⊆); cartesian products; relations and functions
- Directed graphs, paths, reachability, strongly connected components
- Big-O complexity; the complexity classes P, NP, PSPACE, EXPTIME
- Conditional probability and expectation (for Module 3 onward)

##### Motivating defense examples
- Route planning for an armored convoy — what are the actions, states, environment dimensions?
- UAV mission sequencing — task ordering with timing windows; what's deterministic vs. stochastic?
- Logistics resupply — multi-vehicle, multi-cargo problem
- Autonomous ISR tasking — deciding *what* to observe next

#### 2. Methods

##### Method: Foundational logic — atoms, predicates, fluents, ground actions

**What it solves.** Provides the formal vocabulary every subsequent module uses. Without precise definitions of *atom*, *predicate*, *fluent*, and *ground*, you can't read APL or AIMA precisely.

**Description.** A **predicate** is a relation symbol with a fixed arity — e.g. `at(?x, ?l)` is a binary predicate. Substituting constants for the parameters produces an **atom** — e.g. `at(truck, depot)`. A **state** is the set of atoms that hold at a moment in time, under the **closed-world assumption** (any atom not in the state is false). A **fluent** is an atom whose truth value can change over time (declared in PDDL `:predicates`); a *static* atom (like `road(A, B)` in a fixed map) never changes. To **ground** an action schema is to substitute concrete constants for its parameters; a **ground action** has no free variables. The set of ground actions of a schema can be huge — for a schema with three parameters over types of size 10, 50, and 100, there are 50,000 ground actions, and modern planners use *lifted* representations to avoid materializing them all.

**Pseudocode — applicability and progression on atoms.**
```
function APPLICABLE(s, a):
    // s: set of atoms; a: ground action ⟨precond, add, del⟩
    return precond(a) ⊆ s     // closed-world: missing atoms are false

function PROGRESS(s, a):
    require APPLICABLE(s, a)
    return (s \ del(a)) ∪ add(a)
```

**When to use it.**
- Always — these are the primitives used throughout Modules 1–9
- Whenever you read a PDDL file, APL chapter, or AIMA algorithm

**When NOT to use it.**
- Continuous-state problems (Module 8 motion planning) use real-valued configurations rather than atoms
- Probabilistic settings (Module 3) extend the model to distributions over states

**See also.**
- APL §2.2–§2.3 — state-transition systems and state-variable representations
- AIMA 4e §11.1 — definition of classical planning
- Genesereth & Nilsson (1987) — *Logical Foundations of AI*, foundational text

##### Method: State-transition systems Σ = ⟨S, A, E, γ⟩

**What it solves.** Provides a single mathematical object that captures any of the planning models in this course at the right level of generality.

**Description.** A state-transition system is a tuple `Σ = ⟨S, A, E, γ⟩` where:
- `S` is the set of states
- `A` is the set of actions the actor can perform
- `E` is the set of exogenous events (used in Modules 4–6; empty for classical planning)
- `γ : S × (A ∪ E) → 2^S` is the transition function — single-valued in deterministic settings, multi-valued in nondeterministic settings, replaced by `P(s' | s, a)` in probabilistic settings (MDPs)

The whole course is variations on this object: pick which of `E`, the structure of `γ`, the observability of `S`, etc. you assume. Module 1 uses deterministic `γ`. Module 3 uses probabilistic `γ`. Module 5 uses nondeterministic `γ`. Module 7 adds time. Module 8 makes `S` continuous.

**Pseudocode — generic forward enumeration.**
```
function ENUMERATE-REACHABLE(Σ, s0):
    open    ← {s0}
    visited ← {}
    while open ≠ ∅:
        s ← REMOVE(open)
        if s ∈ visited: continue
        visited ← visited ∪ {s}
        for each a ∈ A applicable in s:
            for each s' ∈ γ(s, a):       // multi-valued allows nondet
                if s' ∉ visited: open ← open ∪ {s'}
    return visited
```

**When to use it.**
- As a mental model when reading any later module
- When sizing a problem — count |S|, |A|, |successors| to decide which family of methods applies

**When NOT to use it.**
- Don't try to materialize `S` explicitly for any non-toy problem — |S| is typically exponential. Modern planners reason about `S` symbolically (via PDDL) or sample from it (Modules 3, 8).

**See also.**
- APL §2.2 — state-transition systems
- AIMA 4e §3.1 — problem-solving agents
- LaValle (2006) §2 — discrete planning state spaces (in `references/lavalle_planning_algorithms.pdf`)

##### Method: Environment taxonomy (PEAS + the AIMA dimensions)

**What it solves.** Gives you a checklist for sizing up any new operational problem to decide which family of methods applies before you write a line of code.

**Description.** Russell & Norvig classify task environments along six independent dimensions:
- **Observability** — fully observable (state known exactly) vs. partially observable (only sensor reports). Drives the choice between Modules 1/3 and POMDP material in Module 3.
- **Determinism** — deterministic vs. stochastic vs. nondeterministic. Drives Modules 1 vs. 3 vs. 5.
- **Episodicity** — episodic (each decision is independent) vs. sequential (decisions accumulate). Almost all defense planning is sequential.
- **Dynamism** — static (environment changes only when the actor acts) vs. dynamic (events can occur without the actor). Drives whether you need exogenous events in `Σ`.
- **Discreteness** — discrete states/actions vs. continuous. Drives Modules 1–7 vs. Module 8.
- **Agent count** — single-agent vs. multi-agent (cooperative or adversarial). Multi-agent is touched on in Module 5 (nondeterminism as adversary) and Module 8 (TAMP with humans).

The PEAS framework (**P**erformance measure, **E**nvironment, **A**ctuators, **S**ensors) is a complementary one-page sketch you write at the start of any new project to make the assumptions explicit.

**Pseudocode — none (this is a diagnostic, not an algorithm).**

**When to use it.**
- First thing you do when scoping a new planning problem
- Whenever you suspect you're using the wrong family of methods
- Useful for team alignment — forces everyone to agree on assumptions before coding

**When NOT to use it.**
- Once the problem is well-understood, the taxonomy is a one-time exercise; don't keep relitigating it.

**See also.**
- AIMA 4e §2.3 — Task environments and their properties
- APL §1.1 — actor architecture and the deliberation/execution split

##### Method: Graph search primitives (BFS, DFS, Dijkstra)

**What it solves.** Provides the search-tree machinery every later planner uses (forward A*, AO*, MCTS, RRT). Mastering BFS and DFS at this level makes the rest of the course click faster.

**Description.** Search a graph by maintaining a *frontier* of unexpanded nodes and an *explored* set. Variants differ only in how the frontier is ordered: FIFO queue (BFS), LIFO stack (DFS), priority queue by g (Dijkstra), priority queue by f = g + h (A*, Module 1). Critical concepts: graph search vs. tree search (graph search uses an explored set to avoid revisits), completeness (will it find a solution if one exists?), optimality (will it find the *best* solution?), time/space complexity.

**Pseudocode — generic graph search.**
```
function GRAPH-SEARCH(problem, frontier_strategy):
    frontier ← initialize-frontier(INITIAL-STATE(problem))
    explored ← {}
    while frontier ≠ ∅:
        node ← POP(frontier)         // strategy: FIFO, LIFO, min-priority…
        if GOAL-TEST(node.state): return SOLUTION(node)
        if node.state ∈ explored: continue
        explored ← explored ∪ {node.state}
        for each action a in ACTIONS(node.state):
            child ← CHILD-NODE(node, a)
            if child.state ∉ explored: PUSH(frontier, child)
    return FAILURE
```

**When to use it.**
- Any problem expressible as a discrete state-transition system with countable successors
- Foundational reference for Module 1 (forward/backward search), Module 5 (AND/OR), Module 8 (RRT/PRM)

**When NOT to use it.**
- State space too large to enumerate even partially (use heuristics or sampling)
- Continuous state — use sampling-based planning (Module 8)
- Stochastic transitions — use value iteration / RL (Module 3)

**See also.**
- AIMA 4e §3 — search; §3.4 — uninformed search
- Cormen, Leiserson, Rivest & Stein — *Introduction to Algorithms*, Ch. 22 — graph algorithms reference
- APL Appendix A — graphs and search summary

#### 3. Applications

##### Easy 1 — Classify a UAV reconnaissance mission

<span data-progress="module-0-easy-1">Apply the AIMA environment taxonomy to a real operational problem.</span>

**Problem.** Consider a small fixed-wing UAV tasked with imaging three pre-designated points of interest over a 4-hour mission window, returning to base before fuel exhaustion. The UAV has a camera, a GPS, and a fuel sensor; it can fly at one of three altitudes; weather (wind, clouds) is unpredictable. Classify this task environment along all six AIMA dimensions (observability, determinism, episodicity, dynamism, discreteness, agent count) and justify each call in 1–2 sentences. Then write a one-paragraph PEAS sketch.

<details>
<summary>Outline</summary>

1. Observability — is the full state knowable? Consider what the UAV cannot see directly (battery degradation, GPS denial, threats). Conclude *partially observable*.
2. Determinism — would the same action in the same state always yield the same successor? Wind perturbs flight; weather changes mission feasibility. Conclude *stochastic*.
3. Episodicity — does today's decision depend on yesterday's? Across a single mission, decisions accumulate. Conclude *sequential*.
4. Dynamism — does the environment change while the UAV deliberates? Yes (wind, clouds, possibly threats). Conclude *dynamic*.
5. Discreteness — are states/actions discrete? Position is continuous; altitude is discrete (3 levels); task scheduling is discrete. Conclude *mixed* (hybrid).
6. Agent count — single UAV here, so *single-agent*. Note if it were a multi-UAV mission this would change.
7. Write PEAS: Performance (POI coverage, fuel margin, time), Environment (airspace + weather + POIs), Actuators (control surfaces, camera trigger), Sensors (camera, GPS, fuel gauge).
8. Conclude with which course modules this implies you'd use: Module 3 (POMDP for observability/stochasticity), Module 7 (temporal), Module 8 (motion).

</details>

##### Easy 2 — State-space graph for 2-location 2-package delivery

<span data-progress="module-0-easy-2">Draw a full reachable-state graph by hand.</span>

**Problem.** A truck and two packages exist among two locations A and B. The truck can `drive(A,B)`, `drive(B,A)`, `load(p, loc)`, `unload(p, loc)`. Each package is either at A, at B, or in the truck. The truck starts at A with both packages at A; goal is both packages at B. Enumerate all reachable states from the initial state. Draw the state-transition graph (nodes = states, edges = actions); count reachable states; identify the shortest plan to the goal.

<details>
<summary>Outline</summary>

1. Identify the state variables: truck location (2), package 1 location (3 = A, B, in-truck), package 2 location (3). Naive state space size = 2 × 3 × 3 = 18 but not all are reachable.
2. Start from s0 = `(truck=A, p1=A, p2=A)`. Apply each applicable action; record successors. Repeat until no new states appear.
3. As you go, list each state with a short label (e.g. s0…s_n). The reachable subgraph will be smaller than 18.
4. Edges: label each with the action name. Distinguish forward edges from reverse where they exist (drive is reversible; load/unload are not in this domain unless paired).
5. Identify the goal state `(truck=?, p1=B, p2=B)` and find the shortest action-path from s0 to it via BFS.
6. Report: |reachable states|, |edges|, shortest plan length, and a quick complexity intuition: how does |reachable| scale as you add more packages or locations? (Polynomial in packages × locations, but the reachable graph grows fast.)

</details>

##### Intermediate 1 — Formalize convoy route planning as Σ = ⟨S, A, E, γ⟩

<span data-progress="module-0-intermediate-1">Implement state enumeration and measure growth.</span>

**Problem.** A convoy must visit a sequence of waypoints `W₁, …, W_k` on a road network of `n` locations connected by roads. Each road segment is either `clear` or `blocked`. The convoy can `move(from, to)` if the road is clear. Formalize the problem as Σ = ⟨S, A, E, γ⟩: define `S`, `A`, write `γ` precisely, and decide whether you need exogenous events `E`. Implement a Python state enumerator that builds the full reachable state graph from an initial state. Run it for n ∈ {3, 4, 5, 6, 7, 8} on randomly generated road networks; plot |reachable| as a function of n; estimate the scaling exponent.

<details>
<summary>Outline</summary>

1. Choose a state representation. Minimal: convoy location + which waypoints have been visited so far. State variables: location (n), visited-set (2^k). |S| ≤ n × 2^k.
2. Define `A` as `{move(l1, l2) : (l1, l2) is a road}` — instantiate per network.
3. Decide on `E`: if road status is static you don't need exogenous events. If status changes you do — start without `E`, add later as an extension.
4. Implement `γ(s, a)`: enforce road `clear`, update location, mark waypoint visited if location == waypoint.
5. Write a BFS state enumerator that explores from s0 and collects all reachable states.
6. Generate random connected road networks via random spanning-tree + extra edges. Place `k = ⌊log₂ n⌋` random waypoints.
7. Run the enumerator for n = 3..8; record |reachable| and wall-clock time.
8. Plot on log-log axes; fit a slope; estimate the scaling exponent (should be roughly linear in n × 2^k, exponential in the number of waypoints).
9. Discuss: what happens if you add a `road_status: clear|blocked` fluent? |S| multiplies by 2^(# roads). This motivates symbolic / heuristic methods in Module 1.

</details>

##### Hard 1 — Compare reactive vs. deliberative architecture for an autonomous logistics drone

<span data-progress="module-0-hard-1">Write a short architecture-decision argument applicable to your team.</span>

**Problem.** A small autonomous logistics drone must deliver supplies between forward operating bases. Two candidate architectures: (a) *purely reactive* — sense-act loop with a behavior tree, no planning; (b) *deliberative + reactive safety layer* — a classical planner computes a route, a BT-based execution layer monitors and aborts if safety conditions fail. Write a 2–3 page architecture decision record (ADR) covering: scenarios where each architecture wins, expected failure modes, replanning latency, verification effort, and a recommendation for an operational tempo of 30-minute missions over a 50 km area. Cite specific course modules that justify your reasoning.

<details>
<summary>Outline</summary>

1. Frame the decision: list operational requirements (latency to first action, replanning latency, sensor-failure handling, deterministic vs. uncertain weather, oversight model).
2. Evaluate (a) reactive — BT only. Pros: fast, simple to verify, no replanning latency. Cons: no global guarantees, no resource reasoning. Cite Module 4A on BT semantics and limits.
3. Evaluate (b) deliberative + reactive — planner computes a route, BT executes. Pros: optimal routes, can reason about fuel/time; can replan on failures. Cons: planner latency on first request, brittleness if domain model is wrong.
4. Identify the *failure modes* of each: BT can't handle unmodeled fuel exhaustion; deliberative can plan an impossible route if the domain is wrong; either can fail on sensor dropout.
5. For 30-minute missions over 50 km: planner latency of seconds is acceptable; replanning latency of seconds is acceptable; expect 1–2 replans per mission. Conclude *(b)* is appropriate.
6. Verification: deliberative architectures need both domain-model verification *and* execution-layer verification; reactive needs only execution-layer. Cite Module 4A for BT verification approach.
7. Reference forward to: Module 1 (planner choice), Module 3 (probabilistic if weather matters), Module 4A (BT execution semantics), Module 5 (nondeterministic recovery), Module 8 (motion planning if obstacles).
8. Write the ADR in a standard template: Context, Decision, Consequences, Alternatives considered.

</details>

---

### Module 1: Deterministic Planning (Weeks 3–8)
*APL Ch 2–4 · AIMA Ch 3, 11*

#### 1. Introduction

##### What problems does this module solve?

You have an actor that can perform a known set of actions in a fully observable, deterministic environment. Given an initial state and a goal, find a sequence of actions that transforms the initial state into a goal state. This is **classical planning** — the most studied corner of automated planning, and the foundation everything else in this course extends.

The model assumes:
- **Deterministic actions** — applying action `a` to state `s` always yields the same successor `s'`
- **Full observability** — the actor knows the current state precisely
- **Static environment** — only the actor changes the world; no exogenous events
- **Discrete time** — actions are instantaneous; durations come in Module 7
- **Closed-world** — atoms not in the state are assumed false

When these assumptions hold (or hold approximately enough), classical planning is the right tool. Real defense problems that fit:
- **Cargo manifest planning** — load N items into K vehicles respecting weight and volume
- **Equipment maintenance sequencing** — order N maintenance tasks under precedence constraints
- **Route clearance ordering** — sequence EOD operations on a road network
- **Mission-phase ordering** — pick an executable order for OPORD phases when each phase has prerequisites

##### How the methods are organized

```
Classical Planning
├── Search algorithms (find a plan)
│   ├── Forward state-space search (progression) — start at s0, search forward
│   ├── Backward state-space search (regression) — start at goal, search backward
│   └── Plan-space search — refine partial plans by adding steps, orderings, links
├── Heuristics (guide the search)
│   ├── Delete relaxation: h⁺, h_max, h_add, hFF
│   └── Pattern databases, landmarks, abstractions
└── Action-model learning (build the domain itself)
    └── LOCM, ARMS — infer PDDL schemas from observed traces
```

Each method addresses a different bottleneck:
- **Forward A***: the workhorse for production planners (Fast Downward, ENHSP). Default choice.
- **Backward search**: matters when goals are sparse and initial states are large.
- **Plan-space (POP)**: gives you partial-order plans you can re-order at execution time — essential for concurrent or temporal extensions.
- **Heuristics**: classical planning is PSPACE-complete; without a good h, you cannot scale.
- **Action-model learning**: when the domain is not given (e.g. modeling adversary behavior from observation).

##### Nomenclature

| Term | Symbol | Meaning |
|---|---|---|
| State | `s` | Set of ground atoms that hold (closed-world: rest are false) |
| Action schema | `⟨name, precond, add, del⟩` | Lifted operator with parameters |
| Ground action | `a` | Schema instantiated with constants |
| Plan | `π` | Sequence of ground actions |
| Goal | `G` | Atoms that must hold at the end |
| Domain | `D` | Types, predicates, action schemas |
| Problem | `P` | `D` plus initial state s0 and goal G |
| Heuristic | `h(s)` | Estimate of cost-to-go from s; admissible iff h(s) ≤ h*(s) |
| Progression | `γ(s, a) = (s \ del(a)) ∪ add(a)` | Apply action forward |
| Regression | `γ⁻¹(G, a) = (G \ add(a)) ∪ precond(a)` | Pull a goal back through an action |

##### Math prerequisites
- Set operations (∪, \, ⊆); logical entailment (⊨)
- Graph search: BFS, DFS, Dijkstra, A*
- Big-O complexity; the classes P, NP, PSPACE
- For optimality proofs: monotone non-decreasing functions and the triangle inequality

##### Complexity
- **PlanSAT** (does *some* plan exist?) is PSPACE-complete in classical STRIPS
- **PlanLEN** (does a plan of length ≤ k exist?) is NP-complete when k is given in unary
- Tractable fragments exist (STRIPS without negative preconditions, single-resource scheduling) but are rarely the operating regime in defense applications

#### 2. Methods

##### Method: Forward State-Space Search (A* with progression)

**What it solves.** Given an initial state s0 and goal G, find a plan whose execution from s0 reaches a state satisfying G.

**Description.** A* search over states. Each node is a state plus the plan that produced it. Expand by applying every action whose preconditions are entailed by the current state; the successor is `(s \ del(a)) ∪ add(a)`. Use a priority queue ordered by `f = g + h`, where g is plan cost so far and h is an estimate of cost-to-go. With an admissible h, A* is optimal; with an inadmissible h, it is satisficing — may not find the optimal plan, but usually finds one fast.

**Pseudocode.**
```
function FORWARD-SEARCH(Σ, s0, G, h):
    if s0 ⊨ G: return []
    open   ← priority-queue with (h(s0), node(s0, [], 0))
    closed ← {}
    while open ≠ ∅:
        (_, node) ← POP-MIN(open)
        (s, plan, g) ← node
        if s ∈ closed: continue
        closed ← closed ∪ {s}
        if s ⊨ G: return plan
        for each a ∈ APPLICABLE(Σ, s):       // precond(a) ⊆ s
            s' ← (s \ del(a)) ∪ add(a)        // progression
            if s' ∉ closed:
                f ← g + cost(a) + h(s')
                PUSH(open, (f, node(s', plan ++ [a], g + cost(a))))
    return FAILURE
```

**A\* optimality (proof sketch).** If h is admissible (h(s) ≤ h*(s) for all s) and consistent (h(s) ≤ c(s, a, s') + h(s')), then f = g + h is monotonically non-decreasing along any path. When A* selects node n for expansion, it has minimum f among open nodes; if n is a goal, no other open node can yield a shorter path, so g(n) = C*. Therefore A* returns an optimal plan.

**When to use it.**
- Default for satisficing or optimal classical planning
- A useful heuristic is available (h⁺, hFF, h_max — see next method)
- State representation is compact enough to enumerate successors quickly
- Plan length is in the tens to thousands; state space ≲ 10⁹ with a strong h

**When NOT to use it.**
- Goals are very sparse and the initial state is very rich → use backward search
- Actions have nondeterministic outcomes → Module 5 (AND/OR search) or Module 3 (MDPs)
- Plans must be partially ordered for concurrency → plan-space planning, then Module 7
- State is continuous (configuration space) → Module 8 (sampling-based motion planning)
- Problem changes online before planning completes → Modules 3, 6 (online replanning, RAE)

**See also.**
- APL §3.1 — Forward State-Space Search
- AIMA 4e §3.4–§3.6 — search algorithms, informed search, heuristics
- Hart, Nilsson & Raphael (1968) — original A*, *IEEE Trans. SSC* 4(2)
- Helmert (2006) — *Fast Downward planner*, *JAIR* 26 — production reference
- Pearl (1984) — *Heuristics: Intelligent Search Strategies*, foundational textbook

##### Method: Backward State-Space Search (Regression)

**What it solves.** Same problem as forward search, but explored from the goal back toward the initial state. Yields the same plan; differs only in search direction and which heuristics work well.

**Description.** Regression treats a sub-goal `G` (a partial state description) as the search node. For each action `a` *relevant* to G — its add effects intersect G and its delete effects do not subsume any of G — regress: replace G with `(G \ add(a)) ∪ precond(a)`. Search terminates when the regressed sub-goal is entailed by s0.

**Pseudocode.**
```
function BACKWARD-SEARCH(Σ, s0, G):
    if s0 ⊨ G: return []
    open   ← priority-queue with (h(G), node(G, []))
    closed ← {}
    while open ≠ ∅:
        (_, node) ← POP-MIN(open)
        (G_curr, plan) ← node
        if G_curr ∈ closed: continue
        closed ← closed ∪ {G_curr}
        for each a ∈ RELEVANT(Σ, G_curr):
            // relevant: add(a) ∩ G_curr ≠ ∅ and del(a) ∩ G_curr = ∅
            G_pre ← (G_curr \ add(a)) ∪ precond(a)
            if s0 ⊨ G_pre: return [a] ++ plan
            if G_pre ∉ closed:
                PUSH(open, (h(G_pre), node(G_pre, [a] ++ plan)))
    return FAILURE
```

**When to use it.**
- Goal is small (few atoms required) and initial state has many irrelevant atoms
- You need to compute a *weakest precondition* for verification
- You want to explore plans that *terminate* a particular way (e.g. enemy in custody, area cleared)

**When NOT to use it.**
- Goals are large or have many disjunctive forms
- Backward branching factor is high (many actions match each sub-goal)
- Modern lifted heuristics (hFF) are designed forward; backward heuristics tend to be weaker

**See also.**
- APL §3.3 — Backward Search
- AIMA 4e §11.2 — algorithms for classical planning
- Bonet & Geffner (2001) — *Planning as heuristic search*, *AIJ* 129

##### Method: Delete-Relaxation Heuristic h⁺ (and h_max, h_add, hFF)

**What it solves.** Provides an admissible (h_max) or fast satisficing (h_add, hFF) cost-to-go estimate for forward A*. Without this, classical planning at scale is hopeless.

**Description.** Form the *delete-relaxed problem* by ignoring all delete effects of all actions — atoms only ever get added. Solve the relaxed problem (which is polynomial in many cases) to get h⁺. h⁺ itself is admissible but NP-hard to compute exactly; in practice three polynomial approximations dominate:
- **h_max(s)** — cost of reaching the *most expensive* atom in G; admissible, often weak
- **h_add(s)** — *sum* of atom costs; not admissible but informative
- **hFF(s)** — extract a *relaxed plan* from the relaxed problem and count its actions; not admissible but very effective in practice (the FF planner family)

**Pseudocode (h_add / h_max via relaxed reachability).**
```
function H-RELAXED(s, G, Σ, mode):              // mode ∈ {max, add}
    h ← map from atom to ∞
    for each p in s: h[p] ← 0
    changed ← true
    while changed:
        changed ← false
        for each action a in Σ:
            if all p in precond(a) have h[p] < ∞:
                cost_pre ← (max if mode = max else sum) over p in precond(a) of h[p]
                for each q in add(a):
                    new_cost ← cost_pre + cost(a)
                    if new_cost < h[q]:
                        h[q] ← new_cost
                        changed ← true
    if any p in G has h[p] = ∞: return ∞
    return (max if mode = max else sum) over p in G of h[p]
```

**hFF (sketch).** After fixed-point reachability, walk *backward* from the goal atoms; for each one pick a "best supporter" action; mark the supporter's preconditions as new sub-goals; accumulate the chosen actions' costs. The resulting count is hFF.

**When to use it.**
- Forward A* on any non-trivial classical-planning domain
- h_max when optimality is required (admissible)
- hFF when fast satisficing planning is acceptable (most defense use cases)

**When NOT to use it.**
- Domain has heavy interaction between delete effects (relaxation throws information away)
- Pure scheduling problems with shared resources — use LP-based heuristics instead
- Numeric or continuous domains — use specialized numeric heuristics (e.g. ENHSP)

**See also.**
- APL §3.2 — Heuristic Functions
- Hoffmann & Nebel (2001) — *FF Planning System*, *JAIR* 14 — origin of hFF
- Bonet & Geffner (2001) — h_max and h_add introduced
- Helmert & Domshlak (2009) — landmark heuristics, *AIJ* 173 — for further depth

##### Method: Partial-Order Planning (POP)

**What it solves.** Produces a *partial-order plan* — a set of actions with ordering constraints — rather than a totally ordered sequence. This matters when execution will be concurrent, when re-ordering is cheap, or when the planner needs to delay commitment.

**Description.** A search in *plan space*. Each node is a (possibly incomplete) plan with steps, ordering constraints, causal links (`a₁ →ₚ a₂` means a₁ provides p for a₂'s precondition), and open conditions (preconditions not yet supported). At each step pick an open precondition, choose an existing or new action that achieves it, add a causal link, and resolve any *threats* (an action that could delete p between a₁ and a₂) via *promotion* (force the threatening action before a₁) or *demotion* (force it after a₂).

**Pseudocode.**
```
function POP(Σ, s0, G):
    a₀_start  ← dummy action, no precond, add = s0
    a₀_finish ← dummy action, precond = G, no effect
    plan.steps     ← {a₀_start, a₀_finish}
    plan.links     ← {}
    plan.orderings ← {a₀_start ≺ a₀_finish}
    plan.open      ← {(p, a₀_finish) for p in G}
    while plan.open ≠ ∅:
        (p, a_need) ← SELECT(plan.open)
        providers ← {a ∈ plan.steps : p ∈ add(a)} ∪ NEW-INSTANCES-WITH-p-IN-ADD(Σ)
        if providers = ∅: return FAILURE
        a_prov ← CHOOSE(providers)              // backtracking choice point
        if a_prov is new: plan.steps ← plan.steps ∪ {a_prov}
        plan.links     ← plan.links ∪ {(a_prov, p, a_need)}
        plan.orderings ← plan.orderings ∪ {a_prov ≺ a_need}
        plan.open      ← plan.open \ {(p, a_need)}
        if a_prov is new:
            plan.open ← plan.open ∪ {(q, a_prov) for q in precond(a_prov)}
        // Resolve threats to existing causal links
        for each (a₁, q, a₂) ∈ plan.links, each a_t ∈ plan.steps:
            if q ∈ del(a_t) and a₁ ≺ a_t ≺ a₂ is consistent with orderings:
                CHOOSE one of:
                  promote: add a_t ≺ a₁
                  demote:  add a₂ ≺ a_t
                if neither preserves consistency: BACKTRACK
    return plan
```

**When to use it.**
- Plans will be executed concurrently (POP gives the partial order directly)
- Plan stability matters: small problem changes should perturb the plan minimally
- You need to combine POP with temporal constraints (Module 7)
- You need to explain *why* each action is in the plan (causal links provide this)

**When NOT to use it.**
- Pure satisficing speed contest — forward A* with hFF is faster on most modern benchmarks
- Domain has dense action interactions (many threats blow up the search)
- You don't need the partial-order structure

**See also.**
- APL §3.4 — Plan-Space Planning
- AIMA 4e §11.2.4 — partial-order planning
- McAllester & Rosenblitt (1991) — *Systematic nonlinear planning*, AAAI — POP foundations
- Penberthy & Weld (1992) — *UCPOP* — clean reference implementation

##### Method: Action-Model Learning (LOCM)

**What it solves.** Given a set of observed action sequences (action names plus object arguments only — no state observations needed), produce a PDDL domain that explains them. Useful when a domain is not given — e.g. modeling enemy unit behavior from observed traces, or bootstrapping a planner for a new device.

**Description.** LOCM (Learning Object-Centered Models) infers per-object *finite-state machines* from the observation traces. Each object goes through transitions caused by named actions. LOCM induces these state machines, minimizes them, and lifts them into PDDL action schemas with preconditions and effects expressed over the inferred object states.

**Pseudocode (simplified).**
```
function LOCM(traces):                          // traces: action sequences with object args
    // Step 1: per-object transition graphs
    fsm ← map from sort to TransitionGraph
    for each trace τ in traces:
        for each ground action a(o₁,…,o_k) in τ:
            for each argument position j:
                sort_j ← inferred sort of o_j
                state_before ← current FSM state of o_j
                state_after  ← new FSM state caused by a in position j
                fsm[sort_j].add_transition(state_before, (a, j), state_after)
    // Step 2: minimize each transition graph (Hopcroft equivalence)
    for each sort: fsm[sort] ← MINIMIZE(fsm[sort])
    // Step 3: introduce predicates for FSM states; lift constants → variables
    schemas ← {}
    for each action name a appearing in traces:
        precond ← per-arg state predicates that must hold before
        effects ← per-arg state predicates that change (add/del)
        schemas[a] ← LIFT(a, precond, effects)
    return schemas
```

**When to use it.**
- Domain is unknown or partially unknown
- You have access to observation traces (logs, replays, sensor records)
- You want to model an opponent or a third-party system without authoring a domain by hand
- Quick bootstrap of a new domain that you'll refine

**When NOT to use it.**
- Trace data is sparse or non-representative (LOCM cannot infer what it never sees)
- Action effects are highly conditional or numeric (LOCM is propositional)
- You need exact, verified models for high-assurance use

**See also.**
- APL §4.2 — Learning Action Specifications
- Cresswell, McCluskey & West (2013) — *Acquiring planning domain models using LOCM*, *KER* 28(2)
- Aineto, Celorrio & Onaindia (2019) — *Learning STRIPS action models with classical planning*, ICAPS — modern alternative
- Yang, Wu & Jiang (2007) — *ARMS* — earlier learning approach

#### 3. Applications

The exercises ramp from hand-tracing on small instances to integrated implementations. Each has a problem statement and a collapsible outline with steps. Mark each one complete when you have an artifact (file, plot, notebook) that demonstrates the result.

##### Easy 1 — Encode 3-location cargo transport in PDDL and trace A*

<span data-progress="module-1-easy-1">Build a small PDDL domain and run a tiny instance through A* by hand.</span>

**Problem.** Write a PDDL domain `cargo.pddl` for a world with three locations `A`, `B`, `C` connected pairwise by roads. There is one truck, two cargo items, and the truck can `load`, `unload`, and `drive`. Then write a problem file `p01.pddl` where the truck starts at `A`, both cargos are at `A`, and the goal is both cargos at `C`. Trace forward A* on paper using the sum variant of h⁺ (delete relaxation) as the heuristic; record the open and closed sets at each iteration until a goal is reached. Finally, solve the same instance with Fast Downward (`--search "astar(ff())"`) and compare your hand-traced plan to the planner's output.

<details>
<summary>Outline</summary>

1. Define `:types`: `location`, `vehicle`, `cargo`.
2. Define `:predicates`: `(at ?x - object ?l - location)`, `(in ?c - cargo ?v - vehicle)`, `(road ?l1 ?l2 - location)`.
3. Write three `:action` schemas — `drive(v, l1, l2)`, `load(c, v, l)`, `unload(c, v, l)` — being explicit about precond, add, del.
4. In `p01.pddl` list objects (`A B C - location`, `truck - vehicle`, `c1 c2 - cargo`), write `:init` and `:goal`.
5. Compute h⁺ for s0 by hand: ignore delete effects; find shortest action chains adding each goal atom; sum the result.
6. Trace A* expansions: for each popped state, list applicable actions, compute successors, compute h⁺ of each, push onto open.
7. Install Fast Downward (or use the Docker image); run `fast-downward.py cargo.pddl p01.pddl --search "astar(ff())"`.
8. Note any divergence — A* with hFF is satisficing on hFF, may not be optimal; compare plan length and explain.

</details>

##### Easy 2 — Regression for weakest precondition

<span data-progress="module-1-easy-2">Use regression by hand to compute the weakest precondition that makes a fixed plan succeed.</span>

**Problem.** Given the cargo domain from Easy 1 and the plan `[drive(truck, A, B), load(c1, truck, B), drive(truck, B, C), unload(c1, truck, C)]`, compute by regression the weakest set of atoms that must hold in the initial state for this plan to (a) be applicable end-to-end and (b) produce the goal `(at c1 C)`. Verify the result by forward-executing the plan from the regressed precondition and confirming the goal is achieved.

<details>
<summary>Outline</summary>

1. Start with G = `{(at c1 C)}` as the post-condition that must hold after the plan.
2. Regress through `unload(c1, truck, C)`: G' = `(G \ add(unload)) ∪ precond(unload)` = `{(in c1 truck), (at truck C)}`.
3. Regress through `drive(truck, B, C)`: G'' = `{(in c1 truck), (at truck B), (road B C)}`.
4. Regress through `load(c1, truck, B)`: G''' = `{(at c1 B), (at truck B), (road B C)}`. Note `(in c1 truck)` was added by load and `(at c1 B)` is in load's precond.
5. Regress through `drive(truck, A, B)`: G'''' = `{(at c1 B), (at truck A), (road A B), (road B C)}`. `(at c1 B)` survives because drive does not delete it.
6. The regressed G'''' is the weakest precondition. Construct an initial state containing exactly G''''; forward-execute the plan; verify `(at c1 C)` holds.

</details>

##### Intermediate 1 — Implement forward A* with hFF in Python

<span data-progress="module-1-intermediate-1">Implement forward state-space search with the hFF heuristic and benchmark it.</span>

**Problem.** Implement forward A* in pure Python (no external planner) over a PDDL-like internal representation. Implement hFF: build the relaxed planning graph by alternating fixed-point passes (atom layer, action layer), then extract a relaxed plan greedily and return its action count. Benchmark on randomly generated grid-logistics problems of size 5×5, 10×10, 15×15 (vary cargo count from 2 to 6). For each instance, record nodes expanded, search time, and plan length. Plot nodes-expanded vs. heuristic value at the root on a log y-axis. Report whether the heuristic is admissible empirically (hFF ≤ true optimal cost on every instance you tested).

<details>
<summary>Outline</summary>

1. Data structures: state as `frozenset` of atom tuples; action schemas as namedtuples with `precond`, `add`, `del` of atom-tuple sets.
2. Implement `applicable(state, action)` and `apply(state, action)`. Test on a 3-location instance.
3. Implement A* with a binary-heap open list; track g, parent, action-from-parent for plan reconstruction. Use a `visited` set keyed on state hash.
4. Build the relaxed planning graph: atom layer 0 = state's atoms; alternate (action layer = applicable actions ignoring del) and (atom layer = previous atoms ∪ all add effects of action layer). Stop when a layer adds no new atoms or all goal atoms are present.
5. Extract relaxed plan: walk backward from goal atoms; for each unsupported atom, pick a layer-earliest supporter, add to plan, mark its preconditions as new sub-goals. Return |relaxed plan|.
6. Generate test instances: write `generate_logistics(grid_size, n_cargo)`. Run the solver on 30 instances per (grid_size, n_cargo) bucket.
7. Use `time.perf_counter` for timing; collect stats into a CSV.
8. Use matplotlib for two plots: (a) nodes_expanded vs. hFF(s0) on log y, (b) search_time vs. instance_size.
9. Compare hFF(s0) to plan length found; the heuristic is empirically admissible iff hFF ≤ optimal in every instance — record any violation (hFF is *not* guaranteed admissible).

</details>

##### Intermediate 2 — Encode an equipment-maintenance scheduling problem in PDDL

<span data-progress="module-1-intermediate-2">Translate a realistic maintenance-scheduling problem into PDDL and solve it.</span>

**Problem.** Model a maintenance domain for 4 vehicles, each requiring 3 maintenance operations (`inspect`, `repair`, `calibrate`) that must be performed in that order. The depot has 2 mechanic resources; only one operation can use a mechanic at a time. Encode as classical PDDL (treat each mechanic as a typed object that is `free` or `busy` via a predicate; serialize by interleaving acquire/release of mechanics). Solve with Fast Downward and report makespan (number of plan steps) and search time. Verify by inspection that the plan respects ordering and resource constraints.

<details>
<summary>Outline</summary>

1. Define `:types`: `vehicle`, `op`, `mechanic`. Use a predicate `(done ?v - vehicle ?op - op)` to track op completion.
2. Encode operation order via three schemas `do-inspect`, `do-repair`, `do-calibrate`, each with `(done ?v ?prior-op)` in its precond.
3. Encode the mechanic resource: predicate `(free ?m)`. Each operation schema requires `(free ?m)`, deletes it, and adds it back at end (model operations as instantaneous; the simplest classical encoding).
4. Write `:problem` file with 4 vehicles, 2 mechanics, all undone, all mechanics free. Goal: `(done v op)` for every vehicle and op.
5. Run Fast Downward. Inspect the plan; check no two mechanics are double-booked and each vehicle's operations are correctly ordered.
6. Vary: 6 vehicles or 1 mechanic; observe how plan length and search time scale.

</details>

##### Hard 1 — Implement partial-order planning (POP) for an EOD task

<span data-progress="module-1-hard-1">Build a partial-order planner and demonstrate threat resolution on a 5-task EOD scenario.</span>

**Problem.** Implement a backtracking partial-order planner. Apply it to an EOD scenario with 5 tasks: `survey-area`, `secure-perimeter`, `disable-device-1`, `disable-device-2`, `dispose`. The planner must produce a partial-order plan that respects preconditions (`secure-perimeter` before any disable; `disable-device-1` and `disable-device-2` independent; `dispose` requires both disables done) and resolves at least two threat conflicts (e.g. an action that temporarily makes the area "unsafe" between secure and disable). Render the resulting plan as a DAG (graphviz). Compare the plan structure to what forward A* on the same domain produces.

<details>
<summary>Outline</summary>

1. Encode the domain as a Python dict of action schemas: each with name, precond, add, del.
2. Represent a partial plan as `(steps, links, orderings, open_conditions)`. Use frozensets internally for fast equality.
3. Implement the main POP loop: pick an open `(p, a_need)`, find providers, try each (backtracking on failure), add link/ordering, push new open conditions if a_prov is new.
4. Implement threat detection: for each causal link `(a₁, p, a₂)` and each step `a_t` with `p ∈ del(a_t)`, check whether `a₁ ≺ a_t ≺ a₂` is consistent. If so, attempt promotion (add `a_t ≺ a₁`) or demotion (add `a₂ ≺ a_t`); if both fail, backtrack.
5. Use a transitive-closure check over the orderings DAG to test consistency.
6. Construct two scenarios where threats arise: e.g., introduce a `cordon-loosen` action that deletes `secure-area`, threatening the link from `secure-perimeter` to `disable-device-1`.
7. Visualize: emit a DOT file from `(steps, orderings, links)`; render with graphviz.
8. Run forward A* on the same domain (reuse your Intermediate 1 planner); show A* returns a totally ordered plan that is one linearization of the POP output.

</details>

##### Hard 2 — Simplified LOCM for action-model learning

<span data-progress="module-1-hard-2">Implement a stripped-down LOCM and recover schemas from observed traces.</span>

**Problem.** Implement a simplified LOCM that takes a set of observation traces (each a list of `action(arg1, arg2, …)` strings, with no state observations) and produces inferred PDDL action schemas. Apply it to 20 traces from your cargo-transport domain; recover schemas; evaluate by replanning held-out problems with the recovered schemas and comparing solve rate and plan length to the ground-truth domain. Discuss the schemas LOCM gets wrong and why.

<details>
<summary>Outline</summary>

1. Generate ground-truth traces: take your cargo PDDL plus Fast Downward; solve 20 randomized instances; extract action sequences only (drop state info).
2. Step 1 of LOCM: infer object sorts. Group constants that appear in the same argument position of the same action; assume each group is a sort.
3. Step 2: build per-sort transition graphs. For each object, walk its trace; each time it appears in an action argument, that's a transition labeled `(action_name, position)`.
4. Step 3: minimize each transition graph (Hopcroft equivalence partitioning). Each remaining state becomes a *state predicate* parameterized by the sort.
5. Step 4: lift schemas. For each action, write precond as the per-arg "before" state predicates and effects as transitions to "after" predicates.
6. Output the inferred schemas as a PDDL file. Diff against the ground-truth domain.
7. Evaluation: hold out 5 instances unseen during learning. Solve each with the inferred schemas using Fast Downward; record solve rate and plan length. Compare to ground-truth solver runs.
8. Failure analysis: list every schema where LOCM produced a wrong precondition or effect; explain why (typically: insufficient state diversity in traces, or hidden conditional effects).

</details>

**Q1 Capstone:** Build a logistics task planner for a supply-depot-to-FOB scenario:
- PDDL domain: vehicles, fuel, cargo, waypoints, weather-blocked routes
- Solver: your A* implementation with h⁺ heuristic
- Evaluation: plan length, nodes expanded, and plan validity across 10 scenarios
- Extension: add a simple online replanner that fixes plans when a route becomes blocked mid-execution

---

## Quarter 2 (Weeks 14–26): Hierarchical Planning + Behavior Trees

**Capstone Q2:** Extend the Q1 planner with an HTN task decomposition layer, and wire up a BT-based reactive execution interface that monitors plan steps and triggers replanning on failure.

---

### Module 2: Hierarchical Task Networks (Weeks 14–18)
*APL Ch 5–7 · AIMA §11.4*

#### 1. Introduction

##### What problems does this module solve?

Classical planning is *blind to domain structure*. It treats every problem as a flat search over states, even when an expert could tell you "to deliver a package, you (1) load it, (2) drive there, (3) unload it." That hierarchy is real procedural knowledge that classical planners cannot use. **Hierarchical Task Networks (HTNs)** are the planning paradigm that lets you encode that procedural knowledge directly, in the form of *methods* that decompose abstract tasks into simpler ones.

HTNs solve problems where:
- A human expert can describe the task as a hierarchy of "to do X, do Y then Z" rules
- The state space is large but the *procedural* space is small (you have 10 high-level tasks, each with 2–3 method variants)
- You want plans that follow operator-doctrine (e.g. OPORD phasing) rather than whatever the optimal raw-PDDL plan happens to be
- Plan length is huge by classical standards but tiny when expressed hierarchically

Real defense problems that fit:
- **Mission planning under doctrine** — `execute-mission` → `phase-1-approach` + `phase-2-engage` + `phase-3-extract`, each with multiple method variants
- **Maintenance workflows** — `service-vehicle` → `inspect` + `repair-faults` + `verify`, with method choice based on detected faults
- **Supply chain coordination** — multi-step logistics workflows where the structure is dictated by SOP
- **Patrol behavior** — `patrol-sector` → `navigate-to-sector` + `sweep-sector` + `report`

##### How the methods are organized

```
HTN Planning
├── Decomposition algorithms (offline planning)
│   ├── Total-order Forward Decomposition (TFD) — SHOP, SHOP2, PyHOP
│   └── Partial-order Forward Decomposition (PFD) — more expressive, harder search
├── Online HTN acting (interleaved with execution)
│   └── Reactive HTN actor — decompose top of stack, execute, observe, recur
└── Learning HTN methods
    ├── From demonstrations (LIHTN, HTN-MAKER) — annotated traces → methods
    └── From plans (HTN-LEARN family) — flat plans → hierarchical methods
```

Each method targets a different concern:
- **TFD** is the workhorse — fast, easy to debug, gives totally-ordered plans suitable for direct execution. Use 90% of the time.
- **PFD** matters when subtask order is genuinely flexible (e.g. concurrent subtasks).
- **Online HTN acting** matters when method execution can fail and the actor must replan a subtree without restarting.
- **HTN method learning** matters when you have many recorded operator missions and want to bootstrap methods from them.

##### Nomenclature

| Term | Meaning |
|---|---|
| Task | A unit of work — primitive (executable) or compound (must be decomposed) |
| Method | A decomposition rule: "to accomplish compound task T (with preconditions P), perform subtasks `s_1, …, s_k`" |
| Task network | A set of tasks plus ordering constraints |
| Decomposition | Replacing a compound task with its method's subtasks |
| Primitive action | A leaf task that maps directly to an executable command |
| Refinement | Synonym for decomposition (APL's preferred term, used heavily in Module 6) |
| HDDL | Hierarchical extension of PDDL — adds `:method`, `:task` declarations |
| SHOP / SHOP2 / PyHOP | Concrete TO-HTN planner implementations |

##### Math prerequisites
- Tree/graph traversal
- Recursive algorithms (HTN decomposition is naturally recursive)
- For PFD: topological sort and partial-order reasoning (from Module 1's POP)
- Familiarity with PDDL from Module 1

##### Complexity
- TO-HTN planning is *undecidable* in general (can encode Turing machines via recursive methods)
- Decidable when the decomposition tree depth is bounded
- In practice TFD planners are fast because methods *prune* search aggressively

#### 2. Methods

##### Method: Total-order Forward Decomposition (TFD)

**What it solves.** Produces a totally-ordered plan from a hierarchical domain — the standard offline HTN planning algorithm used by SHOP, SHOP2, and PyHOP.

**Description.** Maintain a *task list* (the current task network) and a *state*. Process tasks left-to-right. If the first task is primitive and applicable, execute it (simulate progression), prepend it to the plan, and recurse on the remainder. If the first task is compound, try each applicable method in order; for each, replace the compound task with its subtasks (prepended to the rest of the list) and recurse. Backtrack on failure. The "totally ordered" name comes from the fact that subtasks of a method appear sequentially in the task list — there's no concurrency.

**Pseudocode.**
```
function TFD(s, tn, D):
    // s: state; tn: ordered task list; D: domain (operators + methods)
    if tn = []: return []
    t ← FIRST(tn)
    rest ← REST(tn)
    if t is primitive:
        if APPLICABLE(t, s):
            s' ← PROGRESS(s, t)
            sub ← TFD(s', rest, D)
            if sub ≠ FAILURE: return [t] ++ sub
        return FAILURE
    else:  // compound task
        for each method m in METHODS-FOR(t, D):
            if PRECOND(m) ⊆ s:
                new_tn ← SUBTASKS(m) ++ rest    // prepend subtasks
                sub ← TFD(s, new_tn, D)
                if sub ≠ FAILURE: return sub
        return FAILURE
```

**Soundness.** Every plan TFD returns is a valid linearization of a decomposition tree: each primitive is applicable when reached, and the tree's leaves are exactly the plan. Completeness is conditional on a method-ordering heuristic (and method recursion termination).

**When to use it.**
- Domain naturally decomposes into a hierarchy your team can articulate
- Plans need to follow doctrine / SOP rather than be optimal raw-action sequences
- You can afford to author methods (one-time cost, then reusable)
- Fast satisficing planning is more important than optimality

**When NOT to use it.**
- No natural hierarchy exists — use classical planning (Module 1)
- You need genuinely *concurrent* subtasks → use PFD or Module 7 temporal planning
- Methods would interact in complex ways → consider RAE (Module 6) for online refinement

**See also.**
- APL §5.1 — Totally Ordered Tasks
- Nau et al. (2003) — *SHOP2: An HTN planning system*, JAIR 20
- PyHOP — Python reference implementation (github.com/dananau/pyhop)
- Erol, Hendler & Nau (1994) — *Semantics for hierarchical task-network planning*

##### Method: Partial-order Forward Decomposition (PFD)

**What it solves.** Plans where subtask ordering can be partial — i.e. some subtasks can be executed in any order or concurrently. PFD produces a partially-ordered plan, similar in spirit to Module 1's POP but applied at the HTN level.

**Description.** Maintain a *set* of tasks (not an ordered list) with explicit ordering constraints. At each step, pick a task with no unsatisfied predecessors. If it's primitive, execute it; if compound, choose a method and replace the task with its subtasks while preserving ordering constraints. Backtrack on failure.

**Pseudocode.**
```
function PFD(s, U, D):
    // U: set of tasks with partial-order constraints
    if U = ∅: return ∅
    // Try a primitive task with no predecessors
    primitive_ready ← {t ∈ U : t primitive, no predecessors-in U}
    for each t in primitive_ready:
        if APPLICABLE(t, s):
            sub ← PFD(PROGRESS(s, t), U \ {t}, D)
            if sub ≠ FAILURE: return {t} ∪ sub
    // Otherwise pick a compound task with no predecessors
    c ← CHOOSE({t ∈ U : t compound, no predecessors-in U})
    if c = NONE: return FAILURE
    for each method m in METHODS-FOR(c, D):
        if PRECOND(m) ⊆ s:
            U' ← (U \ {c}) ∪ SUBTASKS(m)   // preserve subtask orderings
            sub ← PFD(s, U', D)
            if sub ≠ FAILURE: return sub
    return FAILURE
```

**When to use it.**
- Subtasks within a method are genuinely independent (e.g. `load-cargo` and `refuel` can happen in any order)
- You need to combine HTN with temporal constraints (Module 7) — partial order is required for concurrency
- Multi-actor settings where different actors execute different subtasks in parallel

**When NOT to use it.**
- Subtasks are inherently sequential — TFD is simpler and faster
- Plan stability matters more than concurrency — TFD plans are more predictable

**See also.**
- APL §5.2 — Partially Ordered Tasks
- Erol, Hendler & Nau (1996) — *Complexity results for HTN planning*, AIJ 18
- Bercher, Alford & Höller (2019) — *A survey on hierarchical planning*, IJCAI

##### Method: Reactive HTN Actor (online execution)

**What it solves.** Closes the loop between planning and acting. The actor decomposes the top of the task stack, executes the resulting primitive, observes the new state, and continues — replanning a subtree if a method fails or a precondition becomes unsatisfied.

**Description.** Maintain a *task stack*. Each tick: look at the top task; if primitive and applicable, execute it on the real environment and observe the result; if it failed, replan from this point; if compound, select an applicable method and push its subtasks onto the stack. The advantage over TFD-then-execute is that the actor responds to runtime observations rather than blindly executing a stale plan.

**Pseudocode.**
```
function HTN-ACTOR(initial_task, D, sensor):
    stack ← [initial_task]
    plan_trace ← []
    while stack ≠ ∅:
        t ← TOP(stack)
        s_obs ← sensor.observe()
        if t is primitive:
            if APPLICABLE(t, s_obs):
                EXECUTE(t)
                plan_trace ← plan_trace ++ [t]
                POP(stack)
            else:
                // primitive no longer applicable; replan from t
                HANDLE-FAILURE(stack, s_obs, D)
        else:  // compound task
            m ← SELECT-APPLICABLE-METHOD(t, s_obs, D)
            if m = NONE:
                HANDLE-FAILURE(stack, s_obs, D)
            else:
                POP(stack)
                PUSH-EACH(stack, SUBTASKS(m))      // reverse-order so head goes on top
    return plan_trace
```

**When to use it.**
- Environment is dynamic — methods can fail at runtime
- You want to interleave planning and execution rather than commit upfront
- Production execution managers (this is closest to what BT-based systems do, with extra structure — see Module 4A)

**When NOT to use it.**
- Environment is fully predictable and offline planning is acceptable — TFD is simpler
- You need *guaranteed* plan correctness before execution — use TFD + verification

**See also.**
- APL §6.1 — Reactive HTN Acting
- APL §6.2 — Acting with an Online HTN Planner
- Nau et al. — SHOP2's "interleaved planning and execution" mode

##### Method: Learning HTN Methods from Demonstration (LIHTN)

**What it solves.** Given a set of annotated demonstrations — pairs of (high-level goal, observed action sequence) — induce a set of HTN methods that explain the demonstrations. Useful when you have many recorded missions and want to extract reusable methods automatically.

**Description.** For each demonstration, chunk the action sequence into sub-sequences keyed to sub-goals (provided by the annotation). For each chunk, hypothesize a method: head = the chunk's sub-goal task, preconditions = the state atoms that held before the chunk, subtasks = the chunk's actions (or sub-sub-goals if a sub-annotation exists). Generalize across demonstrations: lift constants to variables, merge methods that differ only in object identities, prune contradictory methods.

**Pseudocode (sketch).**
```
function LIHTN(demonstrations):
    // demonstrations: list of (root_goal, annotated_action_sequence)
    // annotation: tree of (sub_goal, [actions or sub_trees]) nodes
    method_candidates ← {}
    for each (G, tree) in demonstrations:
        for each node (sub_goal, children) in tree:
            actions ← FLATTEN(children)
            s_before ← state_at_start_of(actions)
            m ← Method(
                  head=sub_goal,
                  precond=relevant-atoms-of(s_before),
                  subtasks=[child.sub_goal if compound else child.action
                            for child in children]
                )
            method_candidates.add(m)
    // Lift: replace constants with variables; merge syntactically equivalent methods
    return LIFT-AND-MERGE(method_candidates)
```

**When to use it.**
- You have ≥ ~30 annotated demonstrations covering the methods you want to learn
- You want to bootstrap a domain quickly rather than authoring methods by hand
- The set of sub-goals is known in advance (annotation requires them)

**When NOT to use it.**
- No demonstrations available, or unannotated — use ARMS/LOCM (Module 1) for flat action models
- High-stakes applications where method correctness must be proven — learned methods need validation

**See also.**
- APL §7.1 — Learning Methods from Examples
- Hogg, Muñoz-Avila & Kuter (2008) — *HTN-MAKER*, AAAI
- Zhuo, Hu, Lin et al. (2009) — *Learning HTN method preconditions* — refines preconditions further

#### 3. Applications

##### Easy 1 — Write PyHOP methods for a 4-location convoy and trace TFD

<span data-progress="module-2-easy-1">Author a small HTN domain and run TFD by hand.</span>

**Problem.** Model a 4-location convoy with three transport modes: `drive(A, B)`, `fly(A, B)`, `wait-for-clearance(B)` (a precondition-clearing primitive). The compound task is `get-to(dest)`. Author two methods for `get-to`: (1) `drive-directly(dest)` — requires road clear; (2) `fly-then-drive(staging, dest)` — requires fuel available; fly to staging, then drive. Use PyHOP. Trace TFD by hand on a 2-hop mission `get-to(C)` when the road from start to C is blocked but a staging area B is available. Verify your trace by running PyHOP and comparing.

<details>
<summary>Outline</summary>

1. Install PyHOP (`pip install pyhop3` or clone github.com/dananau/pyhop).
2. Define the domain state as a dict: `{ 'location': 'A', 'road_clear': {('A','B'): True, ...}, 'fuel': 100 }`.
3. Implement the three primitive operators as Python functions returning new state or `False` if inapplicable.
4. Implement the two methods for `get-to` as Python functions returning a task list or `False`.
5. By hand: starting from initial state, simulate TFD on `get-to('C')`. First try `drive-directly('C')` — fails (road blocked). Then try `fly-then-drive(staging='B', dest='C')` — succeeds, produces task list `[fly(A,B), drive(B,C)]`. Both primitives are applicable; record the plan.
6. Run `pyhop.plan(state, [('get-to', 'C')], operators, methods)`; compare its output to your hand trace.
7. Note PyHOP's plan format and how it differs from PDDL's plan format.

</details>

##### Easy 2 — Model a UAV mission in HDDL and verify acyclic decomposition

<span data-progress="module-2-easy-2">Write a small HDDL file and confirm its decomposition graph is acyclic.</span>

**Problem.** Encode a UAV mission with three compound tasks (`execute-mission`, `patrol-sector`, `return-to-base`) and three primitive actions (`take-off`, `fly-to`, `land`). Each compound task should have one or two methods. Write the domain in HDDL (HTN extension of PDDL). Construct the decomposition graph (nodes = tasks, edges = "appears in subtasks of"); verify it's a DAG (no cycles). Write a problem file and solve it with PANDA or another HDDL planner.

<details>
<summary>Outline</summary>

1. HDDL is HTN's standard syntax; reference syntax: github.com/panda-planner-dev/ipc2020-domains.
2. Define `:types`, `:predicates`, `:tasks` (compound), and `:methods`; primitives go in `:action` as usual.
3. `execute-mission` decomposes into `take-off`, `patrol-sector`, `return-to-base`. `patrol-sector` decomposes into a sequence of `fly-to`. `return-to-base` decomposes into `fly-to(base)`, `land`.
4. Construct the graph: vertices = `{execute-mission, patrol-sector, return-to-base, take-off, fly-to, land}`; directed edge `A → B` iff B appears in some method of A. Verify topological sort exists.
5. Write a problem file with initial state (`at base`, fuel full) and a top-level task list `[(execute-mission)]`.
6. Install PANDA or use Online HDDL planner; solve and inspect the plan.

</details>

##### Intermediate 1 — Implement TFD in Python and compare to forward A*

<span data-progress="module-2-intermediate-1">Implement TFD from scratch, compare with Module 1's planner.</span>

**Problem.** Implement TFD in Python (no external library) for a logistics-style domain (truck, packages, locations). Generate 20 random instances of varying size; solve each with both your TFD and your Module 1 forward A* planner. Compare plan length, solve time, and the number of method-decomposition vs. action-application steps. Plot the comparison. Discuss when TFD wins, when A* wins, and why.

<details>
<summary>Outline</summary>

1. Reuse your Module 1 state representation (frozenset of atoms).
2. Encode the logistics domain twice: once as a flat PDDL-style domain (for A*); once as an HTN with `deliver`, `bring-to`, `move` methods (for TFD).
3. Implement TFD recursively; use a depth limit to avoid runaway recursion on misordered methods.
4. Implement instance generator: `gen_instance(n_locs, n_packages)` produces a random initial state and goal.
5. For each instance, run both planners with a 30s timeout; record plan length, time, and method/action counts.
6. Plot: x = instance size; y = solve time, separate lines for TFD and A*. Plot plan length ratio (TFD/A*).
7. Discussion: TFD should be faster because methods prune search; plans may be longer because they follow doctrine rather than optimizing.

</details>

##### Intermediate 2 — PyHOP domain for a multi-phase military operation (OPORD)

<span data-progress="module-2-intermediate-2">Build a realistic, multi-phase HTN domain following operator doctrine.</span>

**Problem.** Encode a 4-phase OPORD as an HTN: `(execute-OPORD)` → `(phase-1-staging)` + `(phase-2-movement-to-contact)` + `(phase-3-objective)` + `(phase-4-consolidation)`. Each phase has 2–3 method variants depending on force composition (mechanized vs. light infantry vs. mixed). Test on 10 scenarios with varying force compositions; record which methods get chosen and report plan length.

<details>
<summary>Outline</summary>

1. Define state variables: `force_composition`, `terrain`, `enemy_intel`, `phase_complete` flags.
2. Define top-level task `execute-OPORD` with one method that calls the four phase tasks in order.
3. For each phase, write 2–3 methods keyed off force composition. E.g., `phase-2-movement-to-contact` has methods `mechanized-advance`, `light-infantry-flank`, `mixed-overwatch-bound`.
4. Primitives: `move(unit, from, to)`, `report(status)`, `consolidate(unit, loc)`, etc.
5. Generate 10 scenarios varying force composition and terrain.
6. Run PyHOP; record which methods were chosen for each scenario and the resulting plan length.
7. Discuss how doctrine baked into methods produces plans that match operator expectations.

</details>

##### Hard 1 — Online HTN execution with method-failure handling

<span data-progress="module-2-hard-1">Implement reactive HTN acting; inject failures; measure recovery.</span>

**Problem.** Implement the reactive HTN actor (pseudocode 2.3 above) for a simulated convoy mission. Build a simulator that injects route-blocked events at random intervals. The actor must detect method failure and replan the affected subtree without restarting. Run 50 trials; measure mission completion rate, average replan count per mission, and total wall-clock time.

<details>
<summary>Outline</summary>

1. Build a simulator that models convoy state and randomly blocks roads with probability p per tick.
2. Implement the task stack and tick loop per pseudocode 2.3.
3. On `APPLICABLE(t, s_obs)` returning false for a primitive, mark the *method* that introduced t as failed; pop back up to the compound task and try the next method.
4. Implement `HANDLE-FAILURE`: walk back up the stack to the most recent compound task; try its next applicable method.
5. Run 50 trials, each with random initial state and random failures. Record success/failure and replan count per trial.
6. Plot replan count distribution; compute mean and 90th-percentile completion time.
7. Compare with a baseline that simply re-runs TFD from scratch on every failure — the reactive actor should win on both wall-clock and replan count.

</details>

##### Hard 2 — LIHTN-style method learning from demonstrations

<span data-progress="module-2-hard-2">Learn HTN methods from annotated traces and evaluate on held-out problems.</span>

**Problem.** Generate 30 annotated mission traces from a hand-authored HTN domain (each trace = sequence of primitives plus a tree of sub-goal annotations). Implement simplified LIHTN to induce methods from the traces. Evaluate the learned domain on 10 held-out problems; compare solve rate and plan length against the ground-truth domain.

<details>
<summary>Outline</summary>

1. Author a ground-truth HTN domain in PyHOP; solve 30 random problems; record traces *with* sub-goal annotations.
2. Implement LIHTN: for each trace, walk the annotation tree; for each node create a method with head = sub-goal, subtasks = annotated children, preconditions = state atoms that held before the chunk.
3. Lift methods: replace specific constants with variables; merge methods that are syntactically equivalent after lifting.
4. Build a new PyHOP-compatible domain from the learned methods.
5. Solve 10 held-out problems with the learned domain; record solve rate and plan length.
6. Compare against the ground-truth domain solving the same problems.
7. Discuss failure modes: methods overfit to specific argument patterns, preconditions too restrictive, etc.

</details>

---

### Module 3: Probabilistic Models & Reinforcement Learning (Weeks 19–24)
*APL Ch 8–10 · Sutton & Barto (primary for §10) · AIMA Ch 17*

#### 1. Introduction

##### What problems does this module solve?

The deterministic models of Modules 1 and 2 break down whenever:
- **Sensor noise** means the actor doesn't know the state precisely (partial observability)
- **Actuator slip** means the same action yields different outcomes on different attempts (stochasticity)
- **Adversarial perturbation** (jamming, weather, terrain) is best modeled probabilistically
- **The environment is too complex to model analytically** and you need to *learn* a policy from interaction

This module covers two related but distinct families:
1. **Probabilistic planning** — when you have a probabilistic model `P(s' | s, a)` of the dynamics. Methods: dynamic programming (value/policy iteration), heuristic search (LAO*, RTDP), Monte Carlo Tree Search.
2. **Reinforcement learning** — when you do *not* have an analytic model and must learn a policy from experience. Methods: temporal-difference learning (Q-learning, SARSA), policy gradient (REINFORCE, PPO), deep RL (DQN, actor-critic).

Real defense problems that fit:
- **UAV with sensor dropouts** — partially observable; POMDP
- **Autonomous convoy in contested terrain** — stochastic transitions; MDP
- **Anti-jam frequency hopping** — adversarial spectrum; multi-armed bandit / RL
- **Threat-tracking radar scheduling** — observe-vs-act tradeoff; POMDP
- **Resource allocation under uncertain demand** — stochastic; MDP

##### How the methods are organized

```
Probabilistic & RL
├── Model-based (P, R known) — "Probabilistic planning"
│   ├── Dynamic programming
│   │   ├── Value Iteration
│   │   └── Policy Iteration
│   ├── Heuristic search
│   │   ├── LAO* — heuristic-guided AND/OR search
│   │   └── RTDP — sample-based dynamic programming
│   └── Online — Monte Carlo Tree Search (UCT)
├── Model-free (P, R unknown) — "Reinforcement Learning"
│   ├── Value-based
│   │   ├── Tabular: Q-learning, SARSA
│   │   └── Function approx: DQN and variants
│   └── Policy-based
│       ├── REINFORCE (vanilla policy gradient)
│       └── Actor-critic: PPO, SAC, A2C
└── Partial observability
    └── POMDPs — belief-state MDPs; solved via point-based methods, POMCP
```

Choosing among them:
- Model known and |S| ≤ 10^5: **value iteration** or **policy iteration**
- Model known and |S| large: **RTDP** / **LAO*** (heuristic search) or **MCTS** (online)
- Model unknown, can interact, |S| small: **tabular Q-learning** / **SARSA**
- Model unknown, can interact, |S| large or continuous: **DQN** / **PPO**
- Partially observable: **POMDP** (point-based for small, **POMCP** for large)

##### Nomenclature

| Term | Symbol | Meaning |
|---|---|---|
| MDP | `⟨S, A, P, R, γ⟩` | States, actions, transition probabilities, reward function, discount factor |
| Transition probability | `P(s' \| s, a)` | Prob of landing in s' after a in s |
| Reward function | `R(s, a, s')` | Immediate reward for transition |
| Discount factor | `γ` | In [0, 1); how much future reward matters |
| Value function | `V^π(s)` | Expected return under policy π starting in s |
| Optimal value | `V*(s) = max_π V^π(s)` | Maximum achievable expected return |
| Q-function | `Q^π(s, a)` | Expected return after taking a in s then following π |
| Policy | `π : S → A` (det.) or `π(a \| s)` (stochastic) | Action selection rule |
| Belief state | `b(s)` | In POMDPs: distribution over states given observation history |
| Return | `G_t = Σ_{k=0}^∞ γ^k r_{t+k+1}` | Cumulative discounted reward |
| TD error | `δ = r + γ V(s') - V(s)` | One-step prediction error |

##### Math prerequisites
- Probability: joint, conditional, marginal distributions; expected value
- Linear algebra: eigenvalues for contraction-mapping proofs
- Calculus: gradients for policy-gradient methods; chain rule for backprop in DQN
- Stochastic processes: Markov chains (for the Markov property)
- Optimization: stochastic gradient descent (for DQN, PPO)

#### 2. Methods

##### Method: Value Iteration

**What it solves.** Given an MDP with known transition probabilities and rewards, compute the optimal value function V* and the optimal policy π*. Foundational dynamic-programming algorithm.

**Description.** Initialize `V(s) = 0` for all states. Repeatedly apply the **Bellman optimality operator**: `V_new(s) = max_a Σ_{s'} P(s'|s,a) [R(s,a,s') + γ V(s')]`. Stop when the maximum change `Δ` falls below a threshold. Extract the policy by taking the action that achieves the max at each state.

**Pseudocode.**
```
function VALUE-ITERATION(MDP, ε):
    V ← {s: 0 for all s ∈ S}
    repeat:
        Δ ← 0
        for each s ∈ S:
            V_new(s) ← max_a Σ_{s'} P(s'|s, a) [R(s, a, s') + γ V(s')]
            Δ ← max(Δ, |V_new(s) - V(s)|)
        V ← V_new
    until Δ < ε(1 - γ) / (2γ)         // guarantees ε-optimal policy
    π*(s) ← argmax_a Σ_{s'} P(s'|s, a) [R(s, a, s') + γ V(s')]
    return π*, V
```

**Convergence proof (sketch).** The Bellman optimality operator T is a γ-contraction in the L∞ norm: `||TV - TV'||_∞ ≤ γ ||V - V'||_∞`. By the Banach fixed-point theorem, repeated application converges geometrically to a unique fixed point V*. The threshold ε(1 - γ)/(2γ) on Δ guarantees the extracted policy is ε-optimal.

**When to use it.**
- MDP is fully specified (you know P and R)
- |S| × |A| × |S'| fits in memory (typically up to ~10^7 transitions)
- You want guaranteed convergence to the optimum
- Reference benchmark to compare RL methods against

**When NOT to use it.**
- State space is too large (use sampling methods like MCTS or function approximation)
- You don't have P and R (use RL)
- Continuous states/actions (use approximate methods)

**See also.**
- APL §9.1 — Dynamic Programming Algorithms
- Sutton & Barto §4.4 — Value Iteration (in `references/sutton_barto_rl_2020.pdf`)
- Bellman (1957) — *Dynamic Programming* — original reference
- Puterman (1994) — *Markov Decision Processes* — rigorous treatment

##### Method: Policy Iteration

**What it solves.** Same problem as value iteration, but typically converges in fewer iterations (though each iteration is more expensive). Often preferred when |A| is small.

**Description.** Alternate two phases: **policy evaluation** — given current policy π, compute V^π exactly by solving the linear system `V^π(s) = R(s, π(s)) + γ Σ_{s'} P(s'|s, π(s)) V^π(s')`. **Policy improvement** — set `π_new(s) = argmax_a Σ_{s'} P(s'|s,a) [R(s,a,s') + γ V^π(s')]`. Stop when the policy is stable.

**Pseudocode.**
```
function POLICY-ITERATION(MDP):
    π ← arbitrary policy
    repeat:
        // Policy evaluation: solve (I - γ P^π) V^π = R^π
        V^π ← SOLVE-LINEAR-SYSTEM
        policy_stable ← true
        for each s ∈ S:
            old_a ← π(s)
            π(s) ← argmax_a Σ_{s'} P(s'|s, a) [R(s, a, s') + γ V^π(s')]
            if old_a ≠ π(s): policy_stable ← false
    until policy_stable
    return π, V^π
```

**Policy improvement theorem.** If π' is greedy w.r.t. V^π, then V^{π'}(s) ≥ V^π(s) for all s. Policy iteration converges in finite iterations because |A|^|S| policies and each step strictly improves (or terminates).

**When to use it.**
- MDP is fully specified
- |S| is small enough that solving the linear system (O(|S|^3)) is feasible
- |A| is small (so policy improvement is cheap)
- You want fewer overall iterations than value iteration

**When NOT to use it.**
- |S| is large — the linear-system solve becomes the bottleneck
- Use **modified policy iteration** (a few sweeps of value iteration per policy-evaluation step) as a hybrid

**See also.**
- APL §9.1
- Sutton & Barto §4.3 — Policy Iteration
- Howard (1960) — *Dynamic Programming and Markov Processes* — original

##### Method: Q-Learning (Tabular, Model-Free RL)

**What it solves.** Learn the optimal Q-function (and hence π*) from experience, without knowing P or R. The actor only needs to be able to *act* in the environment and observe rewards.

**Description.** Maintain a table `Q(s, a)`. At each step, choose an action via an ε-greedy policy (exploit best known action with probability 1-ε, explore random with probability ε). Observe the next state and reward. Apply the **Q-learning update**: `Q(s,a) ← Q(s,a) + α [r + γ max_{a'} Q(s', a') - Q(s, a)]`. The bracketed quantity is the **TD error** — the difference between the new estimate and the old one. Q-learning is *off-policy* because the update uses `max_{a'}` regardless of the action actually taken next.

**Pseudocode.**
```
function Q-LEARNING(env, α, γ, ε, episodes):
    Q ← {(s, a): 0 for all s, a}
    for episode = 1..episodes:
        s ← env.reset()
        while s not terminal:
            if random() < ε: a ← RANDOM-ACTION()
            else: a ← argmax_{a'} Q(s, a')
            s', r, done ← env.step(a)
            Q(s, a) ← Q(s, a) + α [r + γ max_{a'} Q(s', a') - Q(s, a)]
            s ← s'
    return Q
```

**Convergence.** Q-learning converges to Q* with probability 1 if every (s, a) is visited infinitely often and learning rates satisfy `Σ_t α_t = ∞` and `Σ_t α_t² < ∞` (Robbins-Monro conditions).

**When to use it.**
- Model is unknown, you can interact with the environment
- |S| × |A| fits in memory as a Q-table (~10^6 entries)
- You want a baseline RL algorithm before adding function approximation
- Episodes are short and abundant

**When NOT to use it.**
- State/action space is too large for a table — use DQN
- Off-policy bias matters and you need on-policy guarantees — use SARSA
- Sample efficiency is critical — use model-based RL

**See also.**
- APL §10.2 — Tabular Value-Based RL
- Sutton & Barto §6.5 — Q-learning (free book in `references/sutton_barto_rl_2020.pdf`)
- Watkins & Dayan (1992) — *Q-learning*, Machine Learning 8

##### Method: Monte Carlo Tree Search (UCT)

**What it solves.** Online decision-making in MDPs (and games) where the state space is too large to enumerate but you can simulate the model. Each decision is computed at action time using a simulation budget.

**Description.** Build a search tree rooted at the current state. Each iteration: (1) **selection** — traverse the tree using UCB1, balancing exploitation (high Q) and exploration (low visit count); (2) **expansion** — add a new leaf for an unexplored action; (3) **simulation** — roll out a random (or heuristic) policy to a terminal/depth-limited state; (4) **backpropagation** — update visit counts and value estimates along the traversed path. After the budget, return the action with the highest visit count (or highest Q) at the root.

**Pseudocode.**
```
function UCT(root_state, budget, c):
    root ← Node(state=root_state)
    for i = 1..budget:
        leaf ← TREE-POLICY(root, c)
        reward ← SIMULATE(leaf.state)         // rollout
        BACKPROPAGATE(leaf, reward)
    return argmax_a Q(root, a)

function TREE-POLICY(node, c):
    while node not terminal:
        if node has unexpanded actions:
            return EXPAND(node)
        else:
            // UCB1: balance exploitation vs. exploration
            node ← argmax_child [Q(child) / N(child) +
                                 c * sqrt(ln N(node) / N(child))]
    return node
```

**UCB1 regret bound.** After T iterations at a node, expected regret is `O(√(K · T · ln T))` where K = number of actions. The constant `c` trades exploration vs. exploitation — common default is `√2` for unit-bounded rewards.

**When to use it.**
- State space too large for value iteration
- You have a **simulator** (model) you can call repeatedly
- Decision is computed *online* with a fixed time budget per action (e.g., 200ms)
- Game-tree search (AlphaGo-style) or planning in MDPs with sparse rewards

**When NOT to use it.**
- No simulator and only real-world interaction — use RL methods
- Reward signal is too noisy for rollouts to discriminate good from bad

**See also.**
- APL §9.5 — Online Probabilistic Approaches
- Kocsis & Szepesvári (2006) — *Bandit-based Monte-Carlo planning*, ECML — original UCT
- Browne et al. (2012) — *A survey of MCTS methods*, IEEE Trans. CIAIG
- Silver et al. (2016) — *Mastering the game of Go with deep neural networks and tree search*, Nature

##### Method: Deep Q-Network (DQN)

**What it solves.** Q-learning in problems where the state space is too large for a tabular Q. Replaces the Q-table with a neural network `Q(s, a; θ)`. The pivotal contribution was a stability recipe — replay buffer and target network — that made deep RL with neural Q-functions actually work.

**Description.** Maintain two networks: an *online* network with parameters θ (used to choose actions) and a *target* network with parameters θ_target (used to compute bootstrap targets). Store transitions `(s, a, r, s', done)` in a *replay buffer* D. Each step, sample a mini-batch from D, compute `y = r + γ (1 - done) max_{a'} Q(s', a'; θ_target)`, and update θ via SGD on MSE loss against y. Every C steps, copy θ to θ_target.

**Pseudocode.**
```
function DQN(env, θ, θ_target, D, α, γ, ε, batch_size, C):
    for episode = 1..MAX_EPISODES:
        s ← env.reset()
        for t = 1..T:
            a ← ε-greedy(Q(s, ·; θ))
            s', r, done ← env.step(a)
            D.store((s, a, r, s', done))
            s ← s'
            if |D| ≥ batch_size:
                batch ← SAMPLE(D, batch_size)
                y ← r + γ (1 - done) max_{a'} Q(s', a'; θ_target)
                loss ← MSE(Q(s, a; θ), y)
                θ ← θ - α ∇_θ loss
            if global_step mod C = 0: θ_target ← θ
            if done: break
```

**Stability tricks (the DQN recipe).**
- **Experience replay** — breaks temporal correlation in updates, gives i.i.d.-like samples
- **Target network** — bootstraps from a frozen copy of Q, prevents the "moving target" instability
- **Reward clipping** — `clip(r, -1, 1)` in the original Atari paper; not always needed
- **Frame stacking** — for partial observability, use last 4 frames as the input state

**When to use it.**
- Discrete actions, large or continuous state space
- You can simulate the environment millions of times
- Sample-efficiency is not the primary concern (Q-learning needs millions of frames)

**When NOT to use it.**
- Continuous actions — use DDPG, TD3, or SAC
- Sample-efficiency critical — use model-based RL or actor-critic with PPO
- Stability is paramount — DQN is known to diverge; consider Double DQN or PPO

**See also.**
- APL §10.5 — Deep Value-Based RL
- Mnih et al. (2015) — *Human-level control through deep reinforcement learning*, Nature 518 — the DQN paper
- Sutton & Barto §11 — Off-policy methods with approximation
- Hasselt, Guez & Silver (2016) — *Deep RL with Double Q-learning*, AAAI

##### Method: REINFORCE (Policy Gradient)

**What it solves.** Directly optimize a *parameterized policy* π_θ(a | s) by gradient ascent on expected return. Useful when action spaces are continuous or when value-based methods diverge. The starting point for actor-critic methods (PPO, A2C).

**Description.** Collect a complete trajectory τ by acting with π_θ. For each timestep t, compute the return `G_t = Σ_{k=t}^T γ^{k-t} r_k`. The policy gradient is `∇J(θ) ≈ E_τ [ Σ_t G_t ∇_θ log π_θ(a_t | s_t) ]`. Update θ via gradient ascent. Intuition: actions taken in trajectories with high return become more probable; actions in low-return trajectories become less probable.

**Pseudocode.**
```
function REINFORCE(env, π_θ, α, γ):
    for episode = 1..MAX_EPISODES:
        τ ← ROLLOUT(env, π_θ)    // [(s0, a0, r0), ..., (sT, aT, rT)]
        for t = 0..T:
            G_t ← Σ_{k=t}^T γ^{k-t} r_k
            // Gradient ascent step (with optional baseline subtraction for variance)
            θ ← θ + α G_t ∇_θ log π_θ(a_t | s_t)
    return π_θ
```

**Variance reduction.** Vanilla REINFORCE has high variance — the returns G_t can vary wildly across trajectories. Two standard fixes:
- **Baseline** — subtract `V^π_φ(s_t)` (a learned value function) from G_t before multiplying by the gradient. This is the actor-critic insight.
- **Generalized Advantage Estimation (GAE)** — λ-weighted mix of n-step returns; trades bias for variance.

**When to use it.**
- Continuous action spaces (Gaussian policy)
- Discrete actions with structured output (e.g. natural-language policies)
- You need a stochastic policy (e.g. for exploration or robustness)
- Stepping stone to PPO / A2C, the modern defaults

**When NOT to use it.**
- High-variance returns kill learning — use actor-critic with a baseline
- Single-step decisions — bandit methods are better
- You have access to a model — model-based methods are more sample-efficient

**See also.**
- APL §10.6 — Policy-Based RL
- Sutton & Barto §13 — Policy Gradient Methods
- Williams (1992) — *Simple statistical gradient-following algorithms for connectionist reinforcement learning*, Machine Learning 8 — the original REINFORCE
- Schulman et al. (2017) — *Proximal Policy Optimization*, arXiv — modern default

#### 3. Applications

##### Easy 1 — Formulate a 3×3 grid-world MDP; compute V* by hand

<span data-progress="module-3-easy-1">Hand-execute three sweeps of value iteration on a tiny MDP.</span>

**Problem.** Consider a 3×3 grid with two holes (terminal -1 reward) at positions (1,1) and (2,2), and one goal (terminal +1 reward) at (2,0). The actor starts at (0,0). Actions: up, down, left, right. Transitions are stochastic: intended direction with probability 0.8, perpendicular directions each with probability 0.1. Bumping into a wall keeps the actor in place. γ = 0.9. Encode this MDP. Compute V* by performing 3 sweeps of value iteration by hand. Show the V table after each sweep. Derive the greedy policy from V_3.

<details>
<summary>Outline</summary>

1. Number the states 0..8 (row-major). Identify the 3 terminal states (-1 at 4, -1 at 8, +1 at 6 — adjust to your grid).
2. Build P(s' | s, a) and R(s, a, s') for every (s, a, s'). Note the wall-bump behavior: if intended direction leads off-grid, that probability mass goes back to s.
3. Initialize V(s) = 0 for all non-terminal s; terminal states have V = their terminal reward.
4. Perform sweep 1: for each non-terminal s, compute `V_new(s) = max_a Σ_{s'} P(s'|s,a)[R(s,a,s') + γ V(s')]`. Tabulate.
5. Perform sweeps 2 and 3.
6. Extract π* by argmax at each non-terminal state.
7. Note where the policy is already stable after 3 sweeps; note where more sweeps would change it.

</details>

##### Easy 2 — Trace one Q-learning episode by hand on a 4-state chain

<span data-progress="module-3-easy-2">Update a Q-table step by step.</span>

**Problem.** Consider a 4-state chain MDP: states 0, 1, 2, 3 (state 3 terminal, reward +1). Actions: `left` (move to s-1, reward 0) and `right` (move to s+1, reward 0 except entering 3 gives +1). Start in state 0. α = 0.5, γ = 0.9, ε = 0.0 (greedy) for this trace. Initialize Q = 0 everywhere. Trace one full episode where the actor goes right, right, right. Show the Q-table after each update.

<details>
<summary>Outline</summary>

1. Write down the Q-table: 4 states × 2 actions = 8 cells, all 0.
2. Step 1: s=0, a=right (tie-break arbitrary since Q tied); s'=1, r=0. Update Q(0, right) = 0 + 0.5 * [0 + 0.9 * max(Q(1,·)) - 0] = 0.
3. Step 2: s=1, a=right; s'=2, r=0. Update Q(1, right) = 0 (since max Q(2,·)=0).
4. Step 3: s=2, a=right; s'=3 (terminal), r=+1. Update Q(2, right) = 0 + 0.5 * [1 + 0.9 * 0 - 0] = 0.5.
5. End of episode 1. Tabulate Q after episode.
6. Note: only Q(2, right) is updated to a non-zero value. In subsequent episodes, the value propagates backward.
7. Extra: run a second episode and show propagation to Q(1, right), then Q(0, right).

</details>

##### Intermediate 1 — Implement value iteration and policy iteration in NumPy

<span data-progress="module-3-intermediate-1">Build both algorithms from scratch and benchmark.</span>

**Problem.** Implement value iteration and policy iteration in pure NumPy for tabular MDPs (no external library). Benchmark on stochastic grid worlds of sizes 5×5 to 25×25 (10% hole rate). For each size and algorithm, measure (a) iterations to convergence (ε = 10⁻⁴), (b) wall-clock time, (c) max |V_new - V| per iteration. Plot convergence curves on a log y-axis. Confirm both algorithms produce the same optimal policy.

<details>
<summary>Outline</summary>

1. Build a grid-world MDP generator: random holes, single goal, deterministic-with-slip transitions (0.8 intended, 0.1 each perpendicular).
2. Represent P as a |S| × |A| × |S| numpy array; R as |S| × |A|. Encode terminal states by setting P[term, ·, term] = 1, R[term, ·] = 0.
3. Implement value iteration as a tight numpy loop using vectorized Bellman backups: `V_new = np.max(R + γ * (P @ V), axis=1)`.
4. Implement policy iteration: policy evaluation via `np.linalg.solve(I - γ P^π, R^π)`; policy improvement as argmax.
5. Run on grids 5×5 to 25×25; record iteration count and wall time.
6. Plot: iterations and time vs. grid size; convergence trace (max ΔV per iteration on log y).
7. Verify both algorithms produce identical π*.

</details>

##### Intermediate 2 — Tabular Q-learning on FrozenLake

<span data-progress="module-3-intermediate-2">Tune Q-learning hyperparameters; compare to ground-truth value iteration.</span>

**Problem.** Implement tabular Q-learning for `FrozenLake-v1` (4×4, slippery) from Gymnasium. Sweep α ∈ {0.1, 0.3, 0.5} × γ ∈ {0.9, 0.95, 0.99} × ε-schedules {constant 0.1, linearly decay from 1.0 to 0.01 over 10k steps}. For each config, train 50k steps × 10 seeds. Compare the learned policy's expected return to the value-iteration optimum. Plot learning curves with shaded bands across seeds.

<details>
<summary>Outline</summary>

1. Install `gymnasium`; instantiate `FrozenLake-v1`.
2. Encode the MDP P, R for ground-truth value iteration (use Gymnasium's `env.unwrapped.P` to extract probabilities).
3. Run value iteration to get π*; compute expected return under π* via Monte Carlo (1000 rollouts).
4. Implement tabular Q-learning with the specified hyperparameter grid.
5. For each config, run 50k training steps × 10 seeds; every 1k steps evaluate the greedy policy on 100 episodes; record mean return.
6. Plot learning curves: x = training step, y = mean return; shade ±1 std across seeds; separate panel per hyperparameter axis.
7. Identify the best config; compare its converged return to V*.

</details>

##### Intermediate 3 — UCT on an adversarial route-denial game

<span data-progress="module-3-intermediate-3">Implement MCTS and tune exploration.</span>

**Problem.** Build a simple 2-player game: a "blue" agent starts at one corner of an 8×8 grid and must reach the opposite corner; a "red" agent simultaneously blocks one grid cell per turn. Implement UCT for blue. Vary the exploration constant c ∈ {0.5, 1.0, √2, 2.0, 4.0} and the budget ∈ {100, 1k, 10k} simulations per move. Plot blue's win rate against a random red over 100 games at each (c, budget) point.

<details>
<summary>Outline</summary>

1. Define the game state: (blue_pos, red_blocked_set, turn). Action space: blue moves to neighbor; red picks a cell to block.
2. Implement step, terminal check, winner determination.
3. Implement UCT for blue: node carries state and per-action {N, Q}; tree policy uses UCB1.
4. Simulate (rollout) phase: random uniform actions for both players until terminal.
5. Run experiments: 100 games × 5 c-values × 3 budgets = 1500 games. Use multiprocessing.
6. Plot blue's win rate vs. c (one line per budget).
7. Discuss: optimal c usually around √2 for [0,1] rewards; budget scaling shows diminishing returns.

</details>

##### Hard 1 — DQN for CartPole-v1; ablate replay buffer and target network

<span data-progress="module-3-hard-1">Reproduce the DQN stability recipe and quantify each component.</span>

**Problem.** Implement DQN in PyTorch for `CartPole-v1`. Train three variants: (a) full DQN (replay + target network), (b) no replay (online updates only), (c) no target network (online network used for bootstrap). For each variant, run 5 seeds × 500 episodes. Plot mean episode reward with ±1 std bands. Discuss which component matters more on this task and why.

<details>
<summary>Outline</summary>

1. Set up the network: 2-layer MLP (state → 128 → 128 → |A| Q-values). Adam optimizer.
2. Implement replay buffer with `collections.deque`, max size 10k.
3. Training loop: choose action ε-greedy (linear decay 1.0 → 0.05 over 200 episodes); step; store transition; sample batch; compute target with frozen network; update online network via MSE loss.
4. Copy online → target every 100 steps.
5. Variant (b): skip replay buffer, update on each transition directly.
6. Variant (c): skip target network, use online network for bootstrap.
7. Run 5 seeds × 500 episodes per variant; plot mean ± std reward curves.
8. Discuss: target network usually matters most for stability; replay buffer also helps but CartPole is small enough to be tolerant.

</details>

##### Hard 2 — POMDP for a UAV with noisy target detection; solve with POMCP

<span data-progress="module-3-hard-2">Model partial observability; solve with online sampling-based POMDP planner.</span>

**Problem.** Model a UAV searching for 2 targets in a 4×4 grid. The UAV at position (x, y) can `move(direction)` (deterministic) or `scan()` (returns noisy target detection: P(detect | target in cell) = 0.8, P(detect | no target) = 0.1). Reward: +10 for each target located (scan that returns true above prior threshold), -1 per step. Solve as a POMDP. Use the POMCP algorithm (or pomdp-py library). Evaluate success rate vs. simulation budget on 100 randomized target placements.

<details>
<summary>Outline</summary>

1. Install `pomdp-py` (`pip install pomdp-py`).
2. Define the state: UAV position + target positions. Define the action space: move + scan.
3. Define the observation model: scan returns a Boolean per cell with the specified noise; move returns no observation.
4. Define the reward function as specified.
5. Implement the POMDP using `pomdp-py`'s `Agent` and `Environment` classes.
6. Use POMCP from the library with budget ∈ {1k, 10k, 100k} simulations per action.
7. Run 100 random target placements; record success rate (both targets located) and average steps.
8. Plot success rate vs. budget; plot avg steps vs. budget.

</details>

---

### Module 4A: Behavior Trees — Foundations (Weeks 25–26)
*APL §11.3 · Colledanchise & Ögren paper (primary) · Production context: BT execution manager*

> **Why this module is central:** Your execution manager uses BTs. Modules 4A and 4B together give you the formal foundation, the connection to planning, and the ability to evaluate whether your current BT design is correct and extensible.

#### 1. Introduction

##### What problems does this module solve?

A **Behavior Tree (BT)** is a reactive controller that decides *what to do next* by repeatedly traversing a tree of tasks. Each node in the tree returns one of three values — `Success`, `Failure`, or `Running` — and parent nodes compose these results according to fixed rules. The whole tree gets *ticked* (re-evaluated from the root) at a fixed frequency, typically 10–100 Hz, which gives the controller reactivity to changes in the world.

BTs solve problems where:
- The actor must **respond reactively** to a changing world (you can't precompute a plan because the world changes faster than you can replan)
- The behavior is naturally **hierarchical** (high-level behaviors compose lower-level ones)
- You need **modularity and composability** — adding a new behavior should not require rewriting existing ones
- You need a representation that is **explainable** to operators and **verifiable** by tools

BTs were invented for video-game AI (Halo 2, 2004) and migrated to robotics around 2010. Today they are the dominant reactive-controller representation in defense robotics (Boston Dynamics, NASA JPL, and most US/EU robotics primes use them). Compared to alternatives:
- **FSMs** are more efficient but explode combinatorially when you try to combine many behaviors. BTs are more modular at a small runtime cost.
- **HTNs (Module 2)** are *offline deliberative planners* — they decide the whole plan up front. BTs are *online reactive controllers* — they decide one tick at a time. They are complementary: HTN produces a plan; a BT executes it with recovery.
- **MDPs / RL (Module 3)** maximize expected reward; BTs guarantee specific behavior. BTs are the right tool when you have known behavior to encode, not unknown behavior to learn.

##### How the methods are organized

```
Behavior Trees — Foundations
├── Node types (the BT vocabulary)
│   ├── Control flow: Sequence, Fallback (Selector), Parallel
│   ├── Execution: Action, Condition
│   └── Decorators: Inverter, Repeat, RetryUntilSuccess, Timeout, …
├── Execution semantics (the tick engine)
│   ├── Memoryless (reactive) ticks
│   └── Memory (stateful) ticks
├── Design patterns (idioms)
│   ├── Condition-Action pair
│   ├── Fallback for recovery
│   └── Monitor + Execute
└── Formal model
    ├── BT as a function W → W × {Success, Failure, Running}
    └── Correctness properties: reactivity, modularity, composability, termination
```

Synthesis from goals and conversion from policies are Module 4B.

##### Nomenclature

| Term | Meaning |
|---|---|
| Tick | One traversal of the tree from root, evaluating nodes |
| Status | `Success`, `Failure`, or `Running` — the return value of each tick |
| Root | The top of the tree; what gets ticked from |
| Control flow node | An internal node that composes children — Sequence, Fallback, Parallel |
| Execution node | A leaf node that does work — Action or Condition |
| Decorator | A single-child node that transforms its child's return (Inverter, Retry, Timeout) |
| Memory / Memoryless | Whether a control flow node resumes from the running child or restarts each tick |
| Tick rate | Frequency at which the tree is re-evaluated (typically 10–100 Hz) |
| Blackboard | Shared key/value store used by leaf nodes to communicate (in some BT implementations) |

##### Math prerequisites
- Recursion (BTs are recursively defined)
- Tree data structures and traversal
- For the formal model: state-transition systems (Module 0); discrete-time dynamical systems
- For verification: temporal logic basics (LTL / CTL) — only needed if you go deeper into formal verification

#### 2. Methods

##### Method: Node Types and Tick Semantics

**What it solves.** Provides the formal vocabulary that defines every BT. Understanding these semantics is *the* prerequisite for everything else.

**Description.** A BT is a tree where each internal node is a *control flow node* and each leaf is an *execution node*. On each tick, the root is asked for its status; the root recursively ticks its children according to its type:

- **Sequence (→).** Tick children left-to-right. Return `Failure` on the first child that returns `Failure`; return `Running` on the first child that returns `Running`; return `Success` only if all children return `Success`. Models AND-composition: "do all of these in order."
- **Fallback / Selector (?).** Tick children left-to-right. Return `Success` on the first child that returns `Success`; return `Running` on the first child that returns `Running`; return `Failure` only if all children return `Failure`. Models OR-composition: "try these in order until one succeeds."
- **Parallel (⇉, threshold M of N).** Tick all N children simultaneously. Return `Success` if at least M children return `Success`. Return `Failure` if more than N - M children return `Failure`. Otherwise `Running`. Models concurrent execution.
- **Action.** Performs one command. Return `Running` while executing, `Success` on completion, `Failure` on error.
- **Condition.** Evaluates a predicate on the world state. Returns `Success` if true, `Failure` if false. Never returns `Running`.

**Pseudocode — BT tick engine.**
```
function TICK(node, world_state):
    if node is Sequence:
        for child in node.children:
            status ← TICK(child, world_state)
            if status ≠ SUCCESS: return status
        return SUCCESS

    if node is Fallback:
        for child in node.children:
            status ← TICK(child, world_state)
            if status ≠ FAILURE: return status
        return FAILURE

    if node is Parallel(M):
        results ← [TICK(c, world_state) for c in node.children]
        if count(SUCCESS, results) ≥ M: return SUCCESS
        if count(FAILURE, results) > len(results) - M: return FAILURE
        return RUNNING

    if node is Action:
        return EXECUTE(node.action, world_state)

    if node is Condition:
        return SUCCESS if EVAL(node.predicate, world_state) else FAILURE

    if node is Decorator:
        child_status ← TICK(node.child, world_state)
        return node.transform(child_status)
```

**When to use it.**
- Every BT system uses these semantics — this is the contract you write against
- When debugging a BT, trace through this pseudocode on your tree

**When NOT to use it.**
- These are the *standard* semantics; some libraries (BehaviorTree.CPP, py_trees) add variations like *parallel with sync* — read your library's docs to confirm

**See also.**
- Colledanchise & Ögren — *Behavior Trees in Robotics and AI: An Introduction* (in `references/colledanchise_ogren_behavior_trees.pdf`), §1–§3
- APL §11.3 — Behavior Trees
- BehaviorTree.CPP — most widely-used production BT library (github.com/BehaviorTree/BehaviorTree.CPP)
- py_trees — Python BT library used in ROS2 (github.com/splintered-reality/py_trees)

##### Method: Memory vs. Memoryless Nodes

**What it solves.** Lets you control whether a control-flow node restarts from the leftmost child each tick (memoryless) or resumes from the running child (memory). The choice has large consequences for reactivity vs. efficiency.

**Description.** **Memoryless Sequence** restarts from the first child on each tick, re-evaluating preceding conditions. This is more *reactive*: if a precondition becomes false during execution, the sequence detects it immediately. **Memory (stateful) Sequence** caches which child was running last tick and resumes there directly. This is more *efficient* and matches the intuition of "step-by-step procedure." The same distinction applies to Fallback (memoryless re-tries earlier fallbacks each tick; memory remembers which fallback was running).

**Pseudocode — memory sequence.**
```
// Memoryless sequence: restart from child 0 every tick (default in this course)
// Memory sequence (sequence*): resume from last running child

function TICK-MEMORY-SEQUENCE(node, world_state):
    start_index ← node.running_child_index    // 0 if last result wasn't Running
    for i in start_index..len(node.children) - 1:
        status ← TICK(node.children[i], world_state)
        if status = RUNNING:
            node.running_child_index ← i
            return RUNNING
        if status = FAILURE:
            node.running_child_index ← 0
            return FAILURE
    node.running_child_index ← 0
    return SUCCESS
```

**Reactivity property.** A BT is *reactive* with respect to a condition c iff every tick that traverses past c re-evaluates c. Memoryless sequences are reactive at every condition before the current action; memory sequences skip earlier conditions once past them.

**When to use it.**
- **Memoryless (default in this course)** — reactive behavior; conditions are re-checked every tick; the right choice for safety-critical conditions (e.g., "battery above threshold")
- **Memory** — when an earlier condition is genuinely a one-time guard (e.g., "initial setup completed") and re-evaluating wastes cycles

**When NOT to use it (memory).**
- Safety conditions must be re-checked — never wrap them in memory nodes
- Conditions are cheap to evaluate — the efficiency win is minimal and reactivity matters more

**See also.**
- Colledanchise & Ögren §3.4 — Memory in behavior trees
- BehaviorTree.CPP docs — explicit `Sequence` vs. `SequenceWithMemory` (`SequenceStar`)

##### Method: BT Design Patterns

**What it solves.** Catalog of recurring BT idioms that experienced authors use. Recognizing them shortens BT design from hours to minutes; recognizing anti-patterns prevents production bugs.

**Description.** The vocabulary above (Sequence, Fallback, Action, Condition, Decorator) is small. Most real BTs combine these into a handful of patterns:

- **Condition-Action pair.** `Sequence(Condition(c), Action(a))` — "if c then do a." The reactive form of an if-statement. The condition is re-checked every tick (in memoryless mode), so the action aborts when c becomes false.
- **Fallback for recovery.** `Fallback(TryPrimary, TryFallback, Alert)` — "try the primary; if it fails, try the fallback; if both fail, raise an alert." Common pattern for error handling.
- **Monitor + Execute.** `Sequence(IsStillValid, ExecuteStep)` — wraps an action in a pre-condition check. If the precondition becomes false, the sequence returns Failure and the action aborts.
- **Goal-Action pair.** `Fallback(Condition(GoalReached), Action(ProgressTowardGoal))` — "if at goal stop; else progress." Generalizes to multi-step plans.
- **Decorator-wrapped retry.** `RetryUntilSuccess(Action, max_attempts=3)` — retry an action with a bounded count. Useful for transient failures.
- **Subtree as macro.** Define `BehaviorPickAndPlace` as its own tree, reference it from multiple parents. Modularity in action.

**Anti-patterns to avoid:**
- **Non-reactive sequence with critical condition late.** `Sequence(LongAction, BatteryOk)` — battery is only checked *after* the long action, useless for aborting.
- **Memory on safety conditions.** Wrapping a safety check in a memory node defeats its purpose.
- **Deep nesting without decomposition.** Trees > 6 levels deep become unreadable; refactor into subtrees.
- **Implicit shared state via globals.** Use an explicit blackboard, not module-level variables.

**Pseudocode — pattern composition.**
```
// Goal-Action pattern: progress toward a goal until reached
GoalAction(goal, action) ≡
    Fallback(
        Condition(goal_reached),
        Action(action)
    )

// Pre-and-postcondition pattern: only run action when valid; verify after
GuardedAction(pre, action, post) ≡
    Sequence(
        Condition(pre),
        Action(action),
        Condition(post)        // verifies action achieved expected effect
    )
```

**When to use it (patterns in general).**
- Always — patterns are the unit of reuse in BT design

**When NOT to use it.**
- Don't force a pattern where it doesn't fit; sometimes a custom subtree is clearer

**See also.**
- Colledanchise & Ögren — *Behavior Trees in Robotics and AI*, §5 — Design principles
- Iovino, Scukins, Styrud, Ögren & Smith (2022) — *A survey of behavior trees in robotics and AI*, RAS — patterns and anti-patterns

##### Method: Formal Execution Model and Correctness Properties

**What it solves.** Lets you reason about whether a BT will achieve a goal, terminate, or deadlock. Without a formal model, BT correctness is a code-review activity; with one, you can prove properties (and use verification tools).

**Description.** Formalize a BT as a function `f_T : W → W × {Success, Failure, Running}` where W is the set of world states. Each tick maps a world state to a new world state (since actions modify the world) and a status. A tree achieves goal G from initial state w₀ iff there exists a finite sequence of ticks that reaches a state in G with status `Success`. Several useful properties follow from this:

- **Reactivity.** A subtree is reactive in condition c iff every reachable state through the subtree first evaluates c.
- **Modularity.** A subtree's correctness depends only on its own structure and the world-state effects of its leaves — not on its parent or siblings.
- **Composability.** If subtree T₁ is correct for goal G₁ and T₂ for G₂, then `Sequence(T₁, T₂)` is correct for `G₁ ∧ G₂` if T₁ doesn't undo G₁ during T₂'s execution.
- **Termination.** A BT terminates in finite ticks iff every leaf terminates and the tree has no infinite loops introduced by decorators (e.g., unbounded `Retry`).

**Pseudocode — verifying a BT against a goal via simulation.**
```
function VERIFY-BT-SIMULATION(tree, goal_predicate, initial_states, max_ticks):
    // Property checked: from every initial_state, the tree reaches goal in ≤ max_ticks
    for each w in initial_states:
        for tick = 1..max_ticks:
            status ← TICK(tree, w)
            w ← UPDATE-WORLD(w, tree.last_action)
            if goal_predicate(w) and status = SUCCESS:
                break    // verified for this initial state
        else:
            return FALSE, w    // failed to reach goal from w within max_ticks
    return TRUE, None
```

**When to use it.**
- Specifying BT correctness requirements rigorously
- Before deploying a BT in safety-critical contexts
- As input to model-checking tools (NuSMV, SPIN) for exhaustive verification

**When NOT to use it.**
- Simple BTs with obvious behavior — formal verification is overkill
- Pure perception/data-processing trees where determinism is trivial

**See also.**
- Colledanchise & Ögren §3 — Formal execution model
- Biggar, Zamani & Shames (2020) — *A principled analysis of behavior trees*, arXiv — formal properties
- Colledanchise, Marzinotto, Ögren (2014) — *Performance analysis of stochastic BTs*, ICRA

#### 3. Applications

##### Easy 1 — Design a BT for a supply drone

<span data-progress="module-4a-easy-1">Draw a BT, trace a tick sequence by hand.</span>

**Problem.** A supply drone has the following behavior: fly to a destination; attempt delivery; if delivery succeeds, return to base; if delivery fails (e.g. no recipient), divert to an alternate drop site, then return to base. Design a BT realizing this behavior using only Sequence, Fallback, Action, and Condition nodes. Draw the tree. Trace a tick sequence on a scenario where the drone flies successfully but the primary delivery fails — show node statuses at each tick until completion.

<details>
<summary>Outline</summary>

1. Identify the actions: `FlyTo(dest)`, `Deliver(dest)`, `ReturnToBase`.
2. Identify conditions if any: `AtDestination`, `DeliverySuccessful` (might be embedded in `Deliver` returning Success/Failure).
3. Compose: root is a Sequence(FlyTo, Fallback(Deliver(primary), Sequence(FlyTo(alt), Deliver(alt))), ReturnToBase).
4. Draw the tree as a labeled DAG; annotate each node with its type.
5. Trace ticks: tick 1 — FlyTo returns Running; tick 2..k — FlyTo returns Success on arrival, Deliver(primary) returns Failure, Fallback enters Sequence(FlyTo(alt), Deliver(alt)) which returns Running...
6. Tabulate the (node, status) for each tick until the root returns Success.

</details>

##### Easy 2 — Convert a 3-state FSM to a BT

<span data-progress="module-4a-easy-2">Identify what the BT representation adds over the FSM.</span>

**Problem.** Consider a small FSM with three states: `Idle`, `Navigate`, `Execute`. Transitions: `Idle → Navigate` when a task is assigned; `Navigate → Execute` when arrived; `Execute → Idle` when finished. Convert this FSM to an equivalent BT. Compare side-by-side: how would you add a "recover from obstacle" branch in each representation?

<details>
<summary>Outline</summary>

1. List the FSM states, transitions, and guards as a transition table.
2. Construct the BT: root is a Fallback over the three states' actions, each guarded by a condition. E.g. `Fallback(Sequence(IsIdle, WaitForTask), Sequence(IsNavigating, Navigate), Sequence(IsExecuting, Execute))`.
3. Show that this BT produces the same observable behavior as the FSM.
4. Now extend each: in the FSM, add `Navigate → AvoidObstacle → Navigate` and `Execute → AvoidObstacle → Execute` (4 transitions). In the BT, add one `AvoidObstacle` subtree as a Fallback child *above* the others — single change.
5. Conclude with the BT modularity argument: a new behavior is added by adding a subtree, not modifying existing transitions.

</details>

##### Intermediate 1 — Implement the tick engine in Python

<span data-progress="module-4a-intermediate-1">Build a minimal BT engine from scratch; test on the drone scenario.</span>

**Problem.** Implement the BT tick engine in Python with Sequence, Fallback, Parallel, Action, Condition, and three decorators (Inverter, RetryUntilSuccess, Timeout). Test on the drone scenario from Easy 1; inject a 50% delivery failure rate; run 100 simulated missions; report success rate, average ticks-to-success, and tree-depth statistics.

<details>
<summary>Outline</summary>

1. Define an enum `Status = {SUCCESS, FAILURE, RUNNING}`.
2. Define an ABC `Node` with `tick(world_state) → Status`.
3. Implement `Sequence`, `Fallback`, `Parallel(threshold)`, each as composite Node subclasses.
4. Implement `Action(fn)`, `Condition(pred)` as leaf Node subclasses.
5. Implement decorators: `Inverter(child)`, `RetryUntilSuccess(child, max_n)`, `Timeout(child, max_ticks)`.
6. Build the drone tree; simulate world state changes; record statuses per tick.
7. Inject failures: 50% probability that `Deliver` returns `Failure`.
8. Run 100 simulated missions; collect statistics.
9. Bonus: serialize tree to JSON for inspection.

</details>

##### Intermediate 2 — Add memory nodes; compare reactive vs. memory behavior

<span data-progress="module-4a-intermediate-2">Quantify the reactivity-vs-efficiency tradeoff.</span>

**Problem.** Extend your tick engine with `SequenceWithMemory` and `FallbackWithMemory`. Construct a 5-step mission tree once with all memoryless control flow and once with memory. Inject intermittent condition failures (e.g., battery dips below threshold during step 3); compare behaviors: did the memoryless version detect and abort? Did the memory version finish anyway? Quantify the tick-count overhead of memoryless.

<details>
<summary>Outline</summary>

1. Implement `SequenceWithMemory` per pseudocode 4A.2; same for `FallbackWithMemory`.
2. Build a 5-step mission as `Sequence(check_battery, plan, navigate, execute, report)` — both with and without memory.
3. Simulate a scenario where battery dips below threshold during `navigate` (step 3 of 5).
4. Run both trees in parallel sim; observe: memoryless aborts (returns Failure at step 1's re-check); memory continues (resumes at step 3, doesn't re-check step 1).
5. Measure tick count: memoryless re-evaluates all earlier conditions every tick (more work); memory skips them.
6. Plot tick count over time for both; show abort point for memoryless.
7. Conclude: memoryless is safer; memory is faster; choose per-node based on whether the condition is safety-critical.

</details>

##### Hard 1 — BT for an autonomous ground vehicle; verify formally

<span data-progress="module-4a-hard-1">Combine four behaviors; prove goal-reachability under simplifying assumptions.</span>

**Problem.** Design a BT for an autonomous UGV with four behaviors: navigate-to-waypoint, avoid-obstacle, recharge-battery, report-anomaly. Use the design patterns from the methods section. Formally verify (via simulation across a representative set of initial states) that the BT reaches the navigate-to-waypoint goal under the assumption that obstacles are transient (each obstacle clears within 30 ticks). Identify the *invariants* that hold across all reachable states.

<details>
<summary>Outline</summary>

1. List the behaviors with their preconditions and postconditions.
2. Compose: root is `Fallback(Condition(WaypointReached), Sequence(Condition(BatteryOk), Fallback(Sequence(NoObstacle, NavigateStep), AvoidObstacleStep)), Sequence(BatteryLow, Recharge))` (refine as needed).
3. Add `ReportAnomaly` as a parallel branch with priority.
4. State the invariants: e.g., "battery never below safety threshold while moving," "no command issued while AvoidObstacle is running."
5. Implement a simulator with discrete time; randomize obstacle appearance with 30-tick lifetimes; run 1000 scenarios.
6. For each scenario, record whether the goal was reached and any invariant violations.
7. Pass criterion: 100% goal-reach rate and zero invariant violations.

</details>

##### Hard 2 — Profile your production BT execution manager

<span data-progress="module-4a-hard-2">Apply the formal model to your real production system.</span>

**Problem.** Take a representative subtree from your production BT execution manager. Document its structure (anonymize as needed). Apply the analysis from Colledanchise & Ögren §3 and §5: classify each control-flow node as memoryless or memory; identify which subtrees are reactive vs. non-reactive in their key conditions; identify any anti-patterns (non-reactive sequences with critical conditions, memory on safety conditions, deep nesting). Write a 2-page report with recommendations.

<details>
<summary>Outline</summary>

1. Extract or sketch a representative subtree from the production system.
2. For each control-flow node, list its type and whether memory is enabled.
3. List the safety-critical conditions in the system (battery, communication, geofence, etc.).
4. For each safety condition, trace which tick path reaches it; determine if the path is reactive.
5. List any anti-patterns found; for each, describe the failure mode it enables.
6. Recommend changes: move safety conditions earlier; remove memory from safety branches; refactor deep subtrees.
7. Estimate effort and risk for each recommendation.

</details>

---

**Q2 Capstone:** Extend Q1's logistics planner with two layers:
1. **HTN layer:** Decompose high-level missions into sub-tasks using PyHOP; the output of HTN planning is an ordered task list
2. **BT execution layer:** Convert the task list into a BT at runtime; execute via your tick engine; on Action failure, trigger HTN replanning for the failed subtask
3. **Probabilistic extension:** Model one route segment as an MDP (enemy contact probability); solve with value iteration; use the optimal policy to pick routes in the PDDL domain
- Evaluate: mission completion rate, replanning events, and total execution time on 15 randomized scenarios with injected failures

---

## Quarter 3 (Weeks 27–39): Nondeterminism, Refinement & Temporal Reasoning

**Capstone Q3:** An online task execution system for a multi-step autonomous mission with temporal deadlines, contingent behaviors, and a BT-based execution interface that synthesizes BTs from nondeterministic plans. This is the module most directly applicable to your production system.

---

### Module 4B: Behavior Trees — Synthesis and Planning (Weeks 27–28)
*APL §12.5 · Colledanchise & Ögren §6–7*

#### 1. Introduction

##### What problems does this module solve?

Module 4A established that a Behavior Tree is a reactive controller — a tree of nodes that decides what to do next on each tick. But where does the BT come from? In production, BTs are usually *hand-authored*. That works for small systems, but it has two problems: hand-authored BTs are easy to get subtly wrong, and they don't update automatically as the mission specification or domain model changes.

This module covers the alternative: **automatically synthesize a BT** from a goal specification or from a plan. Two distinct synthesis problems:

1. **Backchaining from a goal.** Given a goal condition G and an action library (each action with `(precond, postcond)`), build a BT that drives the world toward G. The synthesized BT is essentially a goal-action tree: it tries to satisfy G; if not satisfied, it picks a relevant action; if the action's preconditions aren't met, it recursively synthesizes a BT to satisfy them.
2. **Policy → BT conversion.** Given a policy `π : S → A` from a planner — value iteration (Module 3), AO* nondeterministic search (Module 5), or HTN decomposition (Module 2) — build a BT that executes the policy with the right reactivity semantics.

Both produce BTs with correctness guarantees that hand-authored trees lack. The cost is rigidity: synthesized BTs can be large and don't capture engineering intuition the way hand-authored ones do. Most production systems end up using a hybrid: hand-authored *high-level* structure with synthesized *low-level* subtrees.

##### How the methods are organized

```
BT Synthesis
├── Goal-directed synthesis (backchaining)
│   └── Recursively build subtrees to satisfy unsatisfied preconditions
└── Policy-to-BT conversion
    ├── Deterministic policy → linear Sequence (or Tree from branching)
    └── Nondeterministic / stochastic policy → BT with Fallback over outcomes
```

When to use which:
- **Backchaining** — when you have a goal and an action library; no planner needed
- **Policy → BT** — when you already have a policy from a planner; want to deploy it via your BT execution engine

##### Nomenclature

| Term | Meaning |
|---|---|
| Synthesis | Automatically generating a BT (rather than authoring by hand) |
| Backchaining | Building a BT from the goal backward through actions to the initial state |
| Reactive policy | A function from states to actions; what a BT effectively implements |
| Policy graph | A graph where nodes are states and edges are policy choices — converts directly to a BT |
| Loop / cycle | When a policy revisits the same state; requires decorator handling |

##### Math prerequisites
- All of Module 4A (BT semantics, tick engine)
- Module 1's PDDL-style action representation (`precond`, `add`, `del`)
- For policy → BT: familiarity with policies as functions S → A (Module 3) or AND/OR plans (Module 5 preview)

#### 2. Methods

##### Method: Goal-Directed Backchained Synthesis

**What it solves.** Given a goal G and an action library with precondition/postcondition annotations, produces a BT that drives the world toward G. The synthesized BT is correct by construction relative to the action library.

**Description.** Recursively build a BT from the goal. The top-level structure is `Fallback(Condition(G), <plan-to-achieve-G>)` — if G is already true, succeed immediately; otherwise execute a plan. For each action whose postcondition entails G, build a sub-plan: `Sequence(<plan-to-achieve-precond(a)>, Action(a))`. Recurse to build the plan-to-achieve-precond for each unsatisfied precondition. The recursion bottoms out when a precondition is already true in the world state (just a Condition node).

**Pseudocode.**
```
function BT-SYNTHESIS(G, D, depth_limit):
    // G: goal condition (set of atoms); D: action library
    if depth_limit ≤ 0: return FAILURE-LEAF
    relevant_actions ← {a ∈ D : postcond(a) ⊇ G}
    if relevant_actions = ∅:
        return Condition(G)        // hope it's already true; else BT returns Failure
    children ← []
    for each a in relevant_actions:
        // Build sub-tree: try to ensure precond(a), then execute a
        precond_subtree ← BT-SYNTHESIS(precond(a), D, depth_limit - 1)
        children.append(Sequence(precond_subtree, Action(a)))
    return Fallback(
             Condition(G),         // if goal already holds, done
             *children              // else try each relevant action
           )
```

**Correctness.** Under the assumption that actions' postconditions are accurate, the synthesized BT will reach G if any sequence of actions can reach G from the current state. The BT is *reactive*: at each tick the goal condition is re-evaluated, so if the world changes such that G becomes true (or false), the BT responds.

**When to use it.**
- Domain model with `(precond, postcond)` available — you can reuse the PDDL domain from Module 1
- Goal specifications are clean (a set of atoms)
- You want correctness guarantees against the model
- You want the BT to be regenerated automatically when the domain or goal changes

**When NOT to use it.**
- Synthesized BTs can be large (one branch per relevant action at every level)
- Domain has many alternative methods → output is hard to read; consider HTN decomposition (Module 2)
- Conditional effects or numeric fluents — backchaining gets complicated
- For low-level execution (e.g. motor control), hand-authoring is simpler

**See also.**
- Colledanchise & Ögren — *Behavior Trees in Robotics and AI*, §6–§7 — BT synthesis (in `references/colledanchise_ogren_behavior_trees.pdf`)
- Colledanchise, Almeida & Ögren (2019) — *Towards blended reactive planning and acting using behavior trees*, ICRA
- Marzinotto et al. (2014) — *Towards a unified BT framework*, ICRA — early BT synthesis

##### Method: Policy → BT Conversion

**What it solves.** Given a policy `π : S → A` produced by a planner (value iteration, AO* in Module 5, etc.), generate a BT that *executes* the policy with the right reactivity. Useful for deploying planner output into a BT-based execution manager.

**Description.** Walk the policy graph from the initial state. At each state, the policy specifies an action; the action has one or more possible successor states (deterministic → one; nondeterministic → many; stochastic → distribution). For each state, emit a node that executes the action then dispatches to the appropriate sub-BT based on the observed successor state. Loops in the policy graph (revisiting a state) are handled by introducing a `Retry`/`Repeat` decorator that re-enters the subtree.

**Pseudocode.**
```
function POLICY-TO-BT(π, s_initial, S_goal):
    // π: policy graph; S_goal: goal states; γ: transition relation
    bt_cache ← {}      // memoize: state → BT subtree

    function BUILD(s):
        if s in bt_cache: return Reference(bt_cache[s])   // reuse for loops
        if s ∈ S_goal: return Condition("at_goal")        // SUCCESS leaf

        placeholder ← LazyNode()    // for cycle detection
        bt_cache[s] ← placeholder
        a ← π(s)
        outcomes ← {s' : γ(s, a) ⊇ {s'}}     // possible successors
        if |outcomes| = 1:
            subtree ← Sequence(Action(a), BUILD(only(outcomes)))
        else:
            // Dispatch on observed successor
            dispatch ← Fallback(*[
                Sequence(Condition("at " + s'), BUILD(s'))
                for s' in outcomes
            ])
            subtree ← Sequence(Action(a), dispatch)
        placeholder.resolve(subtree)
        bt_cache[s] ← subtree
        return subtree

    return BUILD(s_initial)
```

**When to use it.**
- You already have a policy from a planner and want to deploy via your BT execution engine
- The policy is small enough to materialize as a tree (|S| × branching ~10^3–10^4)
- You need the planner's correctness guarantees in production

**When NOT to use it.**
- Policy is huge — synthesizing the full tree explodes in size
- Continuous states (e.g. motion planning policies) — emit a parametric leaf instead
- You'd rather *interpret* the policy at runtime than compile it to a BT

**See also.**
- APL §12.5 — Generating Behavior Trees
- Colledanchise et al. — *BT synthesis from AND/OR policies*, ICRA 2019
- Iovino et al. (2022) — *A survey of behavior trees*, RAS — also covers learning BTs

#### 3. Applications

##### Easy 1 — Hand-trace backchained synthesis on a 3-action domain

<span data-progress="module-4b-easy-1">Run BT-SYNTHESIS by hand and draw the result.</span>

**Problem.** Consider a tiny domain with three actions: `pickup(o)` requires `near(o)` and adds `holding(o)`; `move-to(o)` requires nothing and adds `near(o)`; `deliver(o)` requires `holding(o)` and adds `delivered(o)`. Goal G = `delivered(box)`. Run `BT-SYNTHESIS(G, D, depth=4)` by hand and draw the resulting tree.

<details>
<summary>Outline</summary>

1. Identify relevant actions for G = `delivered(box)`: only `deliver`. Build `Sequence(plan-precond(deliver), Action(deliver))`.
2. Recurse on `precond(deliver) = holding(box)`. Relevant action: `pickup`.
3. Recurse on `precond(pickup) = near(box)`. Relevant action: `move-to`.
4. Recurse on `precond(move-to) = ∅` — base case, Condition(true) i.e. always succeeds.
5. Compose final tree top-down: `Fallback(Condition(G), Sequence(Fallback(Condition(holding(box)), Sequence(Fallback(Condition(near(box)), Sequence(Condition(true), Action(move-to))), Action(pickup))), Action(deliver)))`.
6. Draw the tree; note the depth (4 levels).
7. Discuss: every goal-action pattern has a `Fallback(Condition(goal), ...)` wrapper, which makes the BT reactive.

</details>

##### Intermediate 1 — Implement BT synthesis for a 4-action domain; verify equivalence

<span data-progress="module-4b-intermediate-1">Build the synthesis algorithm and compare to a hand-authored BT.</span>

**Problem.** Implement BT-SYNTHESIS in Python using your tick engine from Module 4A. Apply it to a 4-action delivery domain. Compare the synthesized BT's behavior to a hand-authored equivalent BT across 20 randomly generated initial states; both should produce the same final state. Measure synthesized tree depth and node count.

<details>
<summary>Outline</summary>

1. Encode the 4-action domain as Python objects: each action has `name`, `precond` (set of atoms), `add`, `del`.
2. Implement BT-SYNTHESIS recursively per the pseudocode; use depth_limit ≤ 6 to avoid infinite recursion.
3. Hand-author the equivalent BT in your tick engine syntax.
4. Generate 20 random initial states (random atom subsets); for each, simulate both BTs to termination; record final state.
5. Verify the final states match in all 20 cases.
6. Measure: synthesized tree node count, depth; compare to hand-authored.
7. Discuss: synthesized trees are usually larger; hand-authored ones encode design intent.

</details>

##### Hard 1 — Convert a nondeterministic policy to a BT

<span data-progress="module-4b-hard-1">Use POLICY-TO-BT on output from a future Module 5 AND/OR planner.</span>

**Problem.** Take a policy output from your future Q3-capstone nondeterministic planner (an AND/OR graph mapping each state to an action). Implement POLICY-TO-BT; convert the policy to a BT; execute the BT in your tick engine on a simulator that reproduces the nondeterminism. Verify mission completion across 50 trials. Compare BT size to the original policy size (state count).

<details>
<summary>Outline</summary>

1. Use a small nondeterministic blocks-world domain (or your Q3 logistics-with-route-blocks domain).
2. Author the policy as a Python dict: `{ state: (action, [possible_successor_states]) }`.
3. Implement POLICY-TO-BT with cycle handling: maintain a cache; if a state is revisited during synthesis, emit a reference rather than recursing infinitely.
4. Build the synthesized BT; render it (graphviz) for inspection.
5. Implement a simulator that randomly picks among nondeterministic successors at execution time.
6. Run the BT in the simulator on 50 random initial states; record mission completion rate.
7. Compare metrics: |states| in policy vs. |nodes| in BT; identify states where the BT loops (Retry decorator engaged).
8. Discuss when policy → BT is worth the conversion vs. interpreting the policy directly.

</details>

---

### Module 5: Nondeterministic Models (Weeks 29–31)
*APL Ch 11–13 · AIMA §4.3*

#### 1. Introduction

##### What problems does this module solve?

Modules 1–4 covered deterministic planning. Module 3 covered probabilistic models — where you know `P(s' | s, a)`. This module covers the third case: actions have multiple possible outcomes, but **you do not know (or cannot assign) probabilities** to them. The actor must plan against *any* possible outcome — sometimes worst-case (adversarial), sometimes just unknown.

Nondeterminism is the right model when:
- An adversary chooses the outcome (electronic warfare, jamming, enemy maneuver)
- Outcomes depend on unmeasurable physical processes (will this grasp succeed? you don't have a calibrated probability)
- You want correctness guarantees rather than expected-value optimization
- Safety / verification matters more than performance

This module also introduces several alternative *execution-structure* representations that handle nondeterminism naturally: **automata** (finite-state machines over input/output alphabets), **Petri nets** (concurrent token-flow models), and — circling back to your production context — **behavior trees**, which are a special case of AND/OR execution structures.

##### Strong, weak, and strong-cyclic solutions

Given a nondeterministic problem, three solution qualities are possible:
- **Strong solution** — the policy reaches the goal in finite steps for *every* possible outcome of every action. The strongest guarantee.
- **Weak solution** — the policy *may* reach the goal under some outcomes (no guarantee). Equivalent to classical planning under the most-likely-outcome assumption.
- **Strong-cyclic solution** — the policy reaches the goal under a *fairness* assumption: every cycle eventually exits. Common in robotics: a grasp may fail repeatedly, but eventually succeeds.

Choosing among them: strong is best when achievable (safety-critical contexts); strong-cyclic is the practical default in robotics; weak is a fallback when stronger solutions don't exist.

##### How the methods are organized

```
Nondeterministic planning & execution
├── Representations
│   ├── Nondeterministic state-transition systems Σ_nd = ⟨S, A, γ_nd⟩
│   ├── Automata (finite, Büchi)
│   ├── Petri nets (concurrency & resources)
│   └── Behavior trees (Module 4A/4B — reactive execution of AND/OR)
├── Planning algorithms
│   ├── AND/OR graph search (AO*) — for strong solutions
│   ├── Determinization techniques (all-outcomes, most-likely) — reduce to classical
│   └── Symbolic planning (BDD-based) — scales to large state spaces
└── Behavior-tree synthesis from policies (Module 4B)
```

##### Defense framing
- Adversarial jamming → nondeterministic outcomes for communication actions
- Manipulation with imperfect grippers → strong-cyclic for retry behaviors
- Fault-tolerant control of multi-redundant systems → strong solutions required
- Mission planning where intel is uncertain — nondeterministic if no probabilities available

##### Nomenclature

| Term | Meaning |
|---|---|
| Nondeterministic transition | `γ_nd(s, a) ⊆ S` — set of possible next states |
| Strong / weak / strong-cyclic | Solution-quality classes (see above) |
| AND node | Plan must succeed for *all* possible outcomes |
| OR node | Plan needs to succeed for *some* action choice |
| Determinization | Reducing a nondet problem to one or more deterministic ones |
| Fairness assumption | Every cyclic path is eventually exited — required for strong-cyclic |
| Symbolic | State sets represented as Boolean formulas (BDDs) rather than enumerated |

##### Math prerequisites
- AND/OR trees and DAGs
- Boolean algebra; binary decision diagrams
- Finite automata; regular languages (for the automata coverage)
- Petri nets are foundational; review markings and firing rules if unfamiliar

#### 2. Methods

##### Method: AND/OR Graph Search (AO*) — Strong Solutions

**What it solves.** Given a nondeterministic problem, produce a *strong* solution policy — one that reaches the goal under every possible outcome of every action.

**Description.** Search alternates OR-nodes (the planner picks an action) and AND-nodes (every outcome of the chosen action must be handled). At an OR-node, try each action; at an AND-node, recursively solve the sub-problem for each outcome. Backtrack from cycles (no strong solution can revisit a state). The output is a *contingent plan* — really a policy π: S → A — that maps each state to the action the actor should take.

**Pseudocode.**
```
function AND-OR-SEARCH(s_initial, goal, γ_nd):
    return OR-SEARCH(s_initial, goal, path={})

function OR-SEARCH(s, goal, path):
    if s ⊨ goal: return {}                  // empty policy succeeds
    if s ∈ path: return FAILURE             // cycle: no strong solution this way
    for each a ∈ ACTIONS(s):
        plan ← AND-SEARCH(γ_nd(s, a), goal, path ∪ {s})
        if plan ≠ FAILURE: return {s: a} ∪ plan
    return FAILURE

function AND-SEARCH(states, goal, path):
    plan ← {}
    for each s' ∈ states:                   // must handle every outcome
        sub_plan ← OR-SEARCH(s', goal, path)
        if sub_plan = FAILURE: return FAILURE
        plan ← plan ∪ sub_plan
    return plan
```

**When to use it.**
- Strong correctness required (safety-critical contexts, fault tolerance)
- State space is moderate (~10^4–10^5 states); larger needs symbolic methods
- You have an explicit nondeterministic action model

**When NOT to use it.**
- No strong solution exists (cycles unavoidable) — switch to strong-cyclic via fairness
- State space too large — use BDD-based symbolic planning
- You actually have probability estimates — use MDP methods (Module 3)

**See also.**
- APL §12.1 — AND/OR Graph Search
- AIMA 4e §4.3 — Search with nondeterministic actions
- Cimatti et al. (2003) — *Weak, strong, and strong cyclic planning via symbolic model checking*, AIJ 147

##### Method: Determinization Techniques

**What it solves.** Reduces a nondeterministic planning problem to one or more deterministic problems that can be solved with the classical planners from Module 1, then handles failure by replanning.

**Description.** Two common determinization strategies:
- **All-outcomes determinization** — split each nondeterministic action into multiple deterministic actions, one per possible outcome. Solve the resulting deterministic problem; the plan covers one branch, replan from the actual outcome at execution time.
- **Most-likely-outcome determinization** — pick the most likely outcome for each action (requires probability estimates, or just pick one). Solve as classical; replan on failure. This is *FF-Replan*-style.

Both are heuristics — they don't give strong-solution guarantees but are massively faster than AO*.

**Pseudocode — all-outcomes determinization.**
```
function ALL-OUTCOMES-DETERMINIZE(D_nd):
    D_det ← empty domain
    for each action a in D_nd:
        for i, outcome in enumerate(γ_nd(a)):
            // Create a new deterministic action per outcome
            a_i ← Action(
                name = a.name + "_outcome_" + i,
                precond = a.precond,
                add = outcome.add,
                del = outcome.del
            )
            D_det.add(a_i)
    return D_det

function PLAN-AND-REPLAN(s_initial, goal, D_nd):
    D_det ← ALL-OUTCOMES-DETERMINIZE(D_nd)
    s ← s_initial
    while not s ⊨ goal:
        plan ← CLASSICAL-PLANNER(s, goal, D_det)        // e.g. forward A*
        if plan = FAILURE: return FAILURE
        s_next ← EXECUTE(plan[0], s)                     // real outcome may differ
        s ← s_next
        // loop: replan from new state
    return SUCCESS
```

**When to use it.**
- Satisficing solutions with replan-on-failure are acceptable
- AO* is too slow on your domain
- You have a good classical planner already (e.g., Fast Downward)

**When NOT to use it.**
- Strong guarantees required — determinization breaks them
- Action failures are expensive (e.g. firing a weapon) — replanning per failure is wasteful

**See also.**
- APL §12.2 — Determinization Techniques
- Yoon, Fern & Givan (2007) — *FF-Replan: A baseline for probabilistic planning*, ICAPS

##### Method: Symbolic Planning (BDD-Based)

**What it solves.** Plans in nondeterministic domains with state spaces too large to enumerate explicitly — uses Binary Decision Diagrams to represent state *sets* compactly.

**Description.** Encode state predicates and the transition relation as Boolean formulas; manipulate them as BDDs. The transition relation `T(s, a, s')` is a BDD over current-state, action, and next-state variables. The reachable set after one step is `T ∧ current ` projected onto the next-state variables. Repeat to compute the full reachable set. For nondeterministic planning, similar techniques compute the set of states from which a strong (or strong-cyclic) policy exists.

**Pseudocode (sketch).**
```
function SYMBOLIC-FORWARD(I, G, T):
    // I, G: BDDs representing initial states and goal states
    // T: BDD representing transition relation T(s, a, s')
    reachable ← I
    while True:
        new_states ← (∃ s, a . T ∧ reachable)[s'/s]  // image computation
        new_states ← new_states ∧ ¬reachable
        if new_states = FALSE: return UNREACHABLE
        reachable ← reachable ∨ new_states
        if (reachable ∧ G) ≠ FALSE: break
    // Extract plan by backward chaining through the BDD
    return EXTRACT-PLAN(reachable, T, I, G)
```

**When to use it.**
- State space too large for explicit search (~10^6+ states)
- Domain has heavy Boolean structure (lots of binary fluents)
- You need strong / strong-cyclic guarantees at scale

**When NOT to use it.**
- BDD ordering matters enormously; bad ordering gives exponential blow-up
- Domain has numeric or continuous state — BDDs are propositional
- Smaller state spaces — explicit AO* is simpler

**See also.**
- APL §12.3 — Planning via Symbolic Model Checking
- Cimatti, Pistore, Roveri & Traverso (2003) — *Weak, strong, and strong-cyclic planning via symbolic model checking*, AIJ 147 — foundational
- Bryant (1986) — *Graph-based algorithms for Boolean function manipulation*, IEEE Trans. Comp. — origin of BDDs
- pyeda — Python BDD library (pyeda.readthedocs.io)

##### Method: Petri Nets for Concurrency & Resources

**What it solves.** Represents concurrent and resource-constrained processes — multi-agent or multi-resource systems where actions consume and produce tokens. Useful for modeling shared-resource conflicts, deadlock analysis, and multi-actor coordination.

**Description.** A Petri net is a bipartite directed graph with *places* (resource holders) and *transitions* (action firings). Places hold *tokens*; transitions fire when input places have enough tokens, consuming them and producing tokens in output places. A *marking* is the token distribution. The set of reachable markings is the state space. Properties of interest: *boundedness* (no place gets unbounded tokens), *liveness* (every transition can always eventually fire), *reachability* (does a target marking exist?).

**Pseudocode — Petri net step semantics.**
```
function PETRI-STEP(net, marking):
    // net: places, transitions, input_arcs, output_arcs
    // marking: dict from place → token count
    enabled ← []
    for each transition t:
        if all input places have ≥ arc_weight tokens:
            enabled.append(t)
    if not enabled: return TERMINAL
    t ← CHOOSE(enabled)            // nondeterministic choice
    new_marking ← copy(marking)
    for each input arc (p, t, w):
        new_marking[p] -= w
    for each output arc (t, p, w):
        new_marking[p] += w
    return new_marking
```

**When to use it.**
- Multi-agent coordination with shared resources (mechanics, tools, comms channels)
- Modeling concurrent workflows where ordering depends on resource availability
- Verifying deadlock-freedom and resource-boundedness

**When NOT to use it.**
- Single-agent sequential planning — overkill
- Continuous-time dynamics — use timed automata or hybrid systems instead

**See also.**
- APL §11.4 — Petri Nets
- Murata (1989) — *Petri nets: Properties, analysis and applications*, Proc. IEEE 77
- SNAKES Python Petri-net library (snakes.readthedocs.io)

#### 3. Applications

##### Easy 1 — AND/OR graph for a nondeterministic pick-and-place

<span data-progress="module-5-easy-1">Draw the AND/OR graph; find the strong solution by inspection.</span>

**Problem.** Consider a 2-step pick-and-place: action `grasp(o)` has nondeterministic outcomes (grasped, slipped) — no probability assigned; action `place(o, l)` has deterministic outcome (placed) if currently holding o, otherwise no-op. Goal: o at location B starting at A. Draw the AND/OR graph. Identify whether a strong solution exists; if not, find a strong-cyclic one.

<details>
<summary>Outline</summary>

1. List states: `{at(o,A)}`, `{holding(o)}` (grasped from A), `{at(o,A)}` after slipped, `{at(o,B)}` (goal).
2. Draw an OR-node at the initial state (action choice: grasp or do-nothing).
3. From `grasp`, draw an AND-node with two outcomes: grasped → holding(o); slipped → still at A.
4. From holding(o), the OR-node is just `place(o, B)` leading to goal.
5. From "still at A," we're back where we started — cycle.
6. No strong solution: the cycle means we may grasp forever without success. But strong-cyclic exists: under fairness, eventually grasp succeeds.
7. Conclude: strong-cyclic policy is `if holding(o): place else: grasp`.

</details>

##### Easy 2 — Petri net for a 2-resource mutex

<span data-progress="module-5-easy-2">Model concurrent resource use; verify boundedness.</span>

**Problem.** Two workers must share 2 mutexes (e.g., access to a shared tool). Each worker repeatedly: requires a mutex, uses it, releases it. Model as a Petri net with 2 mutex-tokens. Verify boundedness (no place gets > 2 tokens), liveness (each worker can always eventually run), and deadlock-freedom (no marking from which no transition can fire).

<details>
<summary>Outline</summary>

1. Define places: `mutex_avail` (initially 2 tokens), `worker_idle_i`, `worker_busy_i` for i = 1, 2.
2. Define transitions: `acquire_i` (input: mutex_avail, worker_idle_i; output: worker_busy_i), `release_i` (input: worker_busy_i; output: mutex_avail, worker_idle_i).
3. Build the reachability graph: starting marking (2, 1, 0, 1, 0); enumerate all reachable markings.
4. Check boundedness: max tokens in mutex_avail = 2 (never more). Each worker_busy place has ≤ 1 token.
5. Check liveness: from every marking, both workers can eventually run.
6. Check deadlock-freedom: no marking has zero enabled transitions.

</details>

##### Intermediate 1 — Implement AO* in Python

<span data-progress="module-5-intermediate-1">Build AND/OR search; compare strong vs. strong-cyclic on 10 problems.</span>

**Problem.** Implement AO* in Python for a nondeterministic blocks-world domain. Each move action can fail with no specified probability (the block slips, returning to the table). Solve 10 randomly generated 4-block stacking problems with (a) strong and (b) strong-cyclic semantics. Report coverage (problems solved per semantics), plan tree size, and execution time.

<details>
<summary>Outline</summary>

1. Encode the nondeterministic blocks-world: each move action has two outcomes (success → block moved, failure → block returns to table).
2. Implement AO* with explicit memoization of state → policy mapping.
3. For strong semantics: backtrack on cycles (no revisit).
4. For strong-cyclic semantics: allow cycles; use fairness — accept a policy iff every cycle has a non-failing exit.
5. Generate 10 random 4-block goal stacks; run both algorithms with a 30-s timeout.
6. Report coverage (how many problems solved), tree node count, execution time.
7. Discuss: strong-cyclic should cover all problems; strong covers fewer because some require accepting potential retries.

</details>

##### Hard 1 — BDD-based symbolic forward planning

<span data-progress="module-5-hard-1">Use BDDs to scale to 20+ Boolean variables.</span>

**Problem.** Implement BDD-based symbolic forward planning for a 15-Boolean-variable domain (e.g., 5 robots × 3 binary state vars). Compare runtime to explicit AO* search. Plot solve time as the number of variables grows from 10 to 25.

<details>
<summary>Outline</summary>

1. Install `pyeda` (`pip install pyeda`). Familiarize with the BDD API.
2. Encode state predicates as Boolean variables.
3. Encode each action's effect as a Boolean function over (current, next) variable pairs.
4. Compute the transition relation T as the disjunction over all action effects.
5. Implement forward image computation: `image(S) = ∃ s, a . T(s, a, s') ∧ S(s)` (substitute s' for s in result).
6. Iterate until reachable ∧ goal ≠ false or fixpoint.
7. Benchmark: scale Boolean vars from 10 to 25. Compare to AO* on same problems (when AO* doesn't time out).
8. Plot solve time on log y-axis; discuss BDD ordering effects.

</details>

---

### Module 6: Hierarchical Refinement Models (Weeks 32–35)
*APL Ch 14–16*

#### 1. Introduction

##### What problems does this module solve?

Module 2's HTNs solved the planning side: given an initial state and a goal, produce a hierarchically decomposed plan. But what about *acting*? In the real world, methods fail at runtime: the route is blocked, the device is broken, the precondition has become false. If you used HTN-then-execute, you'd have to re-plan from scratch whenever a method fails. That's expensive and discards information.

The **Refinement Acting Engine (RAE)** from APL Chapters 14–16 is a closed-loop alternative: it *interleaves* decomposition and execution. RAE maintains a stack of tasks being refined. Each tick, the top of the stack is decomposed one level (if compound) or executed (if primitive). On failure, RAE tries an alternative method for the same task — no full replan needed. RAE pairs naturally with a BT execution layer (Module 4A); the two together give your team a principled framework that handles the cases hand-authored BTs struggle with.

The companion algorithm is **UPOM** — UCT-based Planner via Operational Models — which uses Monte Carlo simulation (Module 3's MCTS, applied to the *method-selection* problem) to pick the *best* method to try first, rather than just trying methods in order.

Relevance to your production context: RAE + UPOM offers an alternative architecture to fully hand-authored BTs. Even if you don't adopt RAE, understanding it helps you reason about where your current BT design falls in the design space — and where it might benefit from RAE-style ideas (e.g., method-selection lookahead).

##### How the methods are organized

```
Hierarchical Refinement
├── Acting
│   └── Refinement Acting Engine (RAE) — online method-by-method decomposition with retry
├── Planning over methods
│   ├── UPOM — UCT lookahead over method choices
│   └── Learning method selection — DNN-trained from RAE rollouts
└── Connection to BTs
    └── A RAE execution stack can be projected onto a dynamically-grown BT
```

##### Nomenclature

| Term | Meaning |
|---|---|
| Refinement | Synonym for decomposition (APL's preferred term) |
| Operational model | A method that *acts* in the world, not just describes outcomes |
| RAE stack | The data structure RAE maintains — tasks under refinement |
| Method retry | When RAE tries another method for the same task after a failure |
| UPOM | UCT-based simulation over method choices (cf. MCTS in Module 3) |

##### Math prerequisites
- Module 2 (HTNs) — RAE is conceptually HTN-with-online-retry
- Module 3 (MCTS / UCT) — UPOM is UCT over methods
- Module 4A (BTs) — for the comparison with BT-based execution

#### 2. Methods

##### Method: Refinement Acting Engine (RAE)

**What it solves.** Online task refinement with method-failure handling, without restarting the plan from scratch on every failure.

**Description.** Maintain a stack of (task, attempted_methods) pairs. On each tick, look at the top of the stack. If it's a primitive command, execute it on the real environment; if it succeeded, pop; if it failed, pop and reinsert the parent compound task with the failed method marked, so the next tick tries an alternative. If the top is a compound task, select a method (using a heuristic or UPOM), push the method's subtasks onto the stack.

**Pseudocode.**
```
function RAE(initial_task, domain, state_estimator):
    stack ← [(initial_task, [], 0)]    // (task, tried_methods, subtask_index)
    while stack ≠ ∅:
        (t, tried, idx) ← TOP(stack)
        s ← state_estimator.current()
        if t is primitive command:
            result ← EXECUTE(t)
            s ← state_estimator.update(result)
            POP(stack)
            if result = FAILURE:
                HANDLE-FAILURE(stack, s, domain)
        else:        // compound task
            m ← SELECT-METHOD(t, s, domain, tried)
            if m = NONE:
                POP(stack)
                HANDLE-FAILURE(stack, s, domain)    // no methods left, propagate
            else:
                POP(stack); PUSH(stack, (t, tried ∪ {m}, 0))   // remember tried
                for subtask in REVERSED(SUBTASKS(m, s)):       // so head goes on top
                    PUSH(stack, (subtask, [], 0))
    return SUCCESS

function HANDLE-FAILURE(stack, s, domain):
    // Failure propagates up: parent must try another method
    // Caller pops the failed sub-stack; this is invoked to clean up
    pass    // most implementations just let the stack pop naturally
```

**When to use it.**
- Method failures are expected at runtime and you have alternative methods
- Replanning from scratch is expensive
- You want plan-stability — failures should perturb the plan locally, not globally

**When NOT to use it.**
- Environment is fully predictable — TFD (Module 2) is simpler
- You need formal correctness guarantees — RAE is heuristic
- Methods don't have alternatives — RAE degrades to single-method HTN

**See also.**
- APL §14.1–§14.2 — Refinement Representation, Refinement Acting Engine
- Patra, Ghallab, Nau & Traverso (2019) — *Acting and planning using operational models*, AAAI
- Compare to Module 2 §6.1 (Reactive HTN Actor) — RAE is the APL formalization

##### Method: UPOM — UCT Method Selection

**What it solves.** Selects the *best* method to try first at each RAE choice point — using Monte Carlo simulation of the rest of the task. The "best" method is the one with the highest simulated expected utility.

**Description.** When RAE reaches a method-selection point, instead of picking the first applicable method (or by heuristic), invoke UCT: simulate the rest of the RAE execution under each candidate method; estimate each method's utility; pick the argmax. The simulator is the operational model itself — RAE re-entered with stochastic outcomes for nondeterministic actions.

**Pseudocode.**
```
function UPOM(task, s, domain, methods, budget):
    // Returns: best method to try first
    stats ← {m: {visits: 0, total_reward: 0} for m in methods}
    for i = 1..budget:
        m ← UCB1-SELECT(stats)        // exploration / exploitation tradeoff
        reward ← SIMULATE-RAE(task, s, domain, first_method=m)
        stats[m].visits += 1
        stats[m].total_reward += reward
    return argmax_m (stats[m].total_reward / stats[m].visits)

function UCB1-SELECT(stats):
    total ← sum(s.visits for s in stats.values())
    return argmax_m (
        stats[m].total_reward / max(stats[m].visits, 1)
        + sqrt(2 * ln(total) / max(stats[m].visits, 1))
    )

function SIMULATE-RAE(task, s, domain, first_method=None):
    // Run RAE in simulation; return cumulative reward (or success indicator)
    sim_stack ← [(task, [], 0)]
    if first_method: bias method-selection to first_method on the first decision
    while sim_stack ≠ ∅:
        // ... (RAE loop but with simulated execution and stochastic outcomes)
        ...
    return cumulative_reward
```

**When to use it.**
- Multiple applicable methods at each choice point with widely different utilities
- Simulation budget is available (you can run RAE in simulation many times per real tick)
- Method choice has long-tail consequences (a bad choice causes cascading failures later)

**When NOT to use it.**
- Single-method-per-task — no choice to make
- Real-time constraints prohibit Monte Carlo simulation per decision
- Domain not simulable accurately enough for rollouts to be useful

**See also.**
- APL §15.3 — An MCTS Planning Algorithm (UPOM)
- Patra, Mason, Bercher, Ghallab, Nau & Traverso (2020) — *UPOM: Learning to act using UCT and operational models*, ICAPS

##### Method: Learning Method Selection from RAE Rollouts

**What it solves.** Replaces UPOM's expensive simulation with a learned neural network that scores methods at each decision point. Combines RAE's runtime efficiency with UPOM's planning quality.

**Description.** Collect RAE-UPOM rollouts: at each method-selection decision, record `(state_features, candidate_methods, chosen_method, eventual_reward)`. Train a network `f(state, method) → predicted_utility`. Deploy RAE with `SELECT-METHOD = argmax_m f(state, m)`.

**Pseudocode (training data collection).**
```
function COLLECT-UPOM-DATA(domain, n_episodes):
    data ← []
    for episode = 1..n_episodes:
        scenario ← RANDOM-SCENARIO(domain)
        rae_trace ← RAE-with-UPOM(scenario, log_decisions=True)
        for decision in rae_trace.decisions:
            data.append({
                'state_features': decision.state,
                'task': decision.task,
                'method_chosen': decision.method,
                'reward': decision.subtree_reward
            })
    return data

function TRAIN-METHOD-SCORER(data):
    // Train f(state, task, method) → reward
    model ← MLP(input_dim=state_dim + task_embed + method_embed)
    model.fit(data, loss=MSE, optimizer=Adam)
    return model
```

**When to use it.**
- After collecting enough RAE-UPOM data to train (~10^3 decisions)
- You want UPOM-quality decisions at RAE speed
- Production deployment where simulation budget is the bottleneck

**When NOT to use it.**
- Domain too small to justify training; UPOM is fine directly
- Method library will change often; you'd need to retrain frequently

**See also.**
- APL §16.1 — Learning to guide RAE and UPOM
- Hierarchical RL literature — many parallels with options framework

#### 3. Applications

##### Easy 1 — Trace RAE on a 3-level task with one failure

<span data-progress="module-6-easy-1">Hand-execute the RAE stack on a resupply mission.</span>

**Problem.** Consider the task `resupply-mission` decomposing into `drive(depot)` + `load(supplies)` + `drive(FOB)` + `unload`. Each subtask is primitive in the simplest model. Trace RAE's stack at each step, including one `load` failure that triggers a method retry (assume the `load` task has a second method `manual-load` that always succeeds).

<details>
<summary>Outline</summary>

1. Diagram the stack at tick 0 (just `[resupply-mission]`).
2. Tick 1: pop resupply-mission, push the four subtasks (in reverse order so head is on top).
3. Ticks 2–N: execute drive(depot), then load(supplies) — fails. Pop the failed primitive; HANDLE-FAILURE finds the parent compound (load with method `auto-load`) and retries with method `manual-load`.
4. Continue executing manual-load (success), then drive(FOB), then unload (success).
5. Show the stack snapshot at each tick.
6. Compare to "blind retry" (just re-run auto-load): RAE switches methods, doesn't retry the failed primitive blindly.

</details>

##### Intermediate 1 — Implement RAE in Python; measure recovery rate

<span data-progress="module-6-intermediate-1">Build RAE and quantify recovery as failure rate increases.</span>

**Problem.** Implement RAE in Python for a simulated 5-room fetch task. Each `move` and `pickup` primitive has a configurable failure probability p (the simulator's controlled variable). Each compound task has 2 methods (a fast/risky one and a slow/safe one). Run 100 trials per p ∈ {0.0, 0.1, 0.2, 0.3, 0.4}. Measure: success rate, average task completion time, method-switch count per trial.

<details>
<summary>Outline</summary>

1. Define a 5-room layout with object locations.
2. Define the compound tasks: `fetch(obj)` → `go-to(loc(obj))` + `pickup(obj)` + `return-home`. `go-to(l)` has two methods: `direct-path` (fast, 1 step, can fail) and `safe-path` (slow, 2 steps, can also fail but at lower rate).
3. Implement RAE per pseudocode 6.1.
4. Implement a simulator: each primitive's outcome is success with probability `(1 - p)` else failure.
5. Run 100 trials per p ∈ {0.0, 0.1, 0.2, 0.3, 0.4}.
6. Record: success rate, average steps to complete, methods-switched count.
7. Plot success rate vs. p and average steps vs. p.

</details>

##### Hard 1 — RAE + UPOM with learned method selection

<span data-progress="module-6-hard-1">Add UPOM lookahead; train a neural method scorer from rollouts.</span>

**Problem.** Extend the Intermediate-1 implementation with UPOM lookahead (UCT over method choices). Then collect 500 rollouts; train a feedforward neural network (Method-Scorer) to predict the reward for each (state, task, method) triple. Compare three policies: (a) greedy method selection, (b) UPOM at deploy time, (c) Method-Scorer (no simulation at deploy). Report mission completion rate and per-decision latency.

<details>
<summary>Outline</summary>

1. Implement UPOM per pseudocode 6.2; budget = 100 simulations per decision.
2. Run 500 episodes with RAE+UPOM; log each decision as `(state_features, task_id, chosen_method, eventual_reward)`.
3. Define state_features: a numeric encoding of relevant world state (room location, holding object, etc.).
4. Train a small MLP (state → method-scores). Use PyTorch. MSE loss on eventual_reward.
5. Implement a third policy: Method-Scorer — at each decision pick `argmax_m model(state, task, m)`.
6. Evaluate all three policies on 200 held-out scenarios.
7. Report success rate and per-decision latency (UPOM is slow; Method-Scorer is fast).

</details>

---

### Module 7: Temporal Models (Weeks 36–39)
*APL Ch 17–19*

#### 1. Introduction

##### What problems does this module solve?

Until now, every action in this course has been *instantaneous* — apply the action, get the successor state, no clock involved. Real operational problems have *time*: actions take measurable duration, some actions can run concurrently, deadlines exist, and synchronization between actors matters. This module covers planning when time is first-class.

Three concerns drive the methods in this module:
1. **Durative actions** — actions take time, and the state during an action's duration matters (you can't double-book the actor).
2. **Concurrency** — multiple actions can run simultaneously; the planner must reason about overlaps.
3. **Uncertainty in durations** — sometimes you don't control how long something takes (contingent durations); the schedule must remain executable across all possible durations.

Real defense problems that fit:
- **Coordinated strike with TOT windows** — multiple vehicles must arrive at a target within a tight time window
- **Multi-vehicle rendezvous** — two convoys must meet at a location; their durations are uncertain
- **Maintenance under contingent repair times** — schedule the rest of the fleet while one repair takes an unknown duration in [4 h, 12 h]
- **Refueling logistics** — a refueler can serve only one client at a time; minimize total time

##### How the methods are organized

```
Temporal Planning
├── Constraint reasoning
│   ├── Simple Temporal Network (STN) — controllable durations, check consistency
│   ├── STN with Uncertainty (STNU) — contingent durations, check controllability
│   └── Dynamic controllability (DC) checking — Morris et al.
├── Temporal planning
│   ├── PDDL 2.1 forward search with durative actions — POPF, OPTIC
│   └── Hybrid planners — alternate symbolic planning + temporal scheduling
└── Online dispatch
    └── STN/STNU dispatcher — execute schedule reacting to observed durations
```

##### Strong, weak, and dynamic controllability

Mirrors Module 5's solution-quality classes for nondeterminism, applied to time:
- **Strong controllability** — one fixed schedule works for *all* possible contingent durations. Most conservative; rarely feasible.
- **Weak controllability** — *some* schedule works for each contingent assignment. The planner is allowed to know durations in advance.
- **Dynamic controllability** — the dispatcher decides execution times *online*, adapting to durations as they're observed. Strikes the right balance for most real systems.

##### Nomenclature

| Term | Meaning |
|---|---|
| Event | A timepoint (action start, action end, or external event) |
| STN | Simple Temporal Network — events plus difference constraints `l ≤ t_j - t_i ≤ u` |
| STNU | STN with Uncertainty — some constraints are *contingent* (the value picked by nature) |
| Consistency | STN has at least one schedule satisfying all constraints |
| Controllability | STNU has a dispatch strategy that succeeds under all contingent durations |
| Makespan | Total time from earliest start to latest end |
| Contingent link | A constraint whose duration is uncontrollable (picked by environment) |
| Durative action | An action with an explicit duration and at-start / at-end / over-all conditions |
| PDDL 2.1 | Temporal extension of PDDL |
| TOT | Time on Target (defense term) — the time window when an action must occur |

##### Math prerequisites
- All-pairs shortest paths (Floyd-Warshall, Bellman-Ford) for STN consistency
- Constraint propagation; CSP basics
- For DC checking: directed-graph cycle detection
- Familiarity with PDDL from Module 1

#### 2. Methods

##### Method: STN Consistency (Floyd-Warshall)

**What it solves.** Decide whether an STN — a set of events plus difference constraints `l_ij ≤ t_j - t_i ≤ u_ij` — has a feasible schedule. Foundation for any time-aware planning.

**Description.** Encode each constraint `t_j - t_i ≤ u_ij` as a directed edge from `i` to `j` with weight `u_ij`, and `t_i - t_j ≤ -l_ij` as a reverse edge. The STN is consistent iff this distance graph has no negative-weight cycles. Run Floyd-Warshall to compute all-pairs shortest paths; if any diagonal `d[i][i] < 0`, the STN is inconsistent.

**Pseudocode.**
```
function STN-CONSISTENT(events, constraints):
    n ← len(events)
    d ← n × n matrix initialized to +∞
    for i in 0..n-1: d[i][i] ← 0
    for (i, j, l_ij, u_ij) in constraints:
        d[i][j] ← min(d[i][j], u_ij)
        d[j][i] ← min(d[j][i], -l_ij)
    // Floyd-Warshall all-pairs shortest paths
    for k in 0..n-1:
        for i in 0..n-1:
            for j in 0..n-1:
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] ← d[i][k] + d[k][j]
    // Negative diagonal ⇒ inconsistent
    for i in 0..n-1:
        if d[i][i] < 0: return FALSE
    return TRUE, d   // d gives tightest bounds on every t_j - t_i
```

**When to use it.**
- Schedule feasibility check
- Tightening user-provided bounds (the all-pairs distance matrix is the tightest equivalent network)
- Subroutine in temporal planners

**When NOT to use it.**
- Durations are uncontrollable (contingent) — use STNU and DC checking
- Constraints are disjunctive (e.g., "either before A or after B") — TCSP territory

**See also.**
- APL §17.1 — Temporal Representation
- Dechter, Meiri & Pearl (1991) — *Temporal constraint networks*, AIJ 49 — original STN paper
- AIMA 4e §11.5 (referenced) for resource/temporal extensions

##### Method: Dynamic Controllability Check (STNU)

**What it solves.** Decide whether an STNU has a dispatch strategy that succeeds under any choice of contingent durations. STN consistency is not enough — even a consistent STNU may have *no* dispatch strategy if contingencies aren't right.

**Description.** A contingent link `(A, c, B)` declares that B's time is chosen by nature in `[l, u]` after A. The DC check (Morris, Muscettola & Vidal 2001) iteratively derives wait constraints — bounds that say "if we must reach j before B occurs, push the latest start back" — until a fixpoint. The classic algorithm has O(n^5) complexity; modern variants (Morris 2014) achieve O(n^3).

**Pseudocode (sketch).**
```
function DYNAMIC-CONTROLLABLE(STNU):
    // STNU: events, ordinary edges, contingent links (A, c, B, l, u)
    changed ← True
    while changed:
        changed ← False
        for each contingent link (A, c, B, l, u):
            for each ordinary edge (B, j, w):     // edges from B to other events
                // Derive new constraint on (A, j) reflecting B's uncertainty
                new_w ← w + l                     // lower-case derivation
                if tightens edge (A, j) to new_w: changed = True
                new_w ← w + u                     // upper-case derivation
                if tightens edge (A, j) to new_w: changed = True
            // … additional reduction rules (forbidden-wait, etc.)
        if NEGATIVE-CYCLE(): return NOT-DC
    return DC
```

**When to use it.**
- Scheduling with uncontrollable durations (sensor return time, repair completion, etc.)
- Before deploying a schedule that depends on contingent events
- Subroutine in temporal planners that handle uncertainty

**When NOT to use it.**
- All durations are controllable — STN consistency suffices
- The strategy can re-plan globally on duration observation — full dynamic re-planning may be simpler than DC

**See also.**
- APL §18.1 — Controllable Temporal Networks
- Morris, Muscettola & Vidal (2001) — *Dynamic control of plans with temporal uncertainty*, IJCAI
- Morris (2014) — *Dynamic controllability and dispatchability relationships*, CPAIOR — O(n^3) DC

##### Method: STNU Dispatching (Online Execution)

**What it solves.** Executes a dynamically-controllable STNU schedule in real time, deciding when to fire each event based on the durations observed so far.

**Description.** Maintain the current "allowed" execution interval for each event from the STNU's distance matrix. Wait until an event's earliest-time is reached and no other constraint blocks it; fire it. When a contingent event occurs, update the distance matrix and continue. The key invariant: at every moment, the remaining STNU is still dynamically controllable.

**Pseudocode (sketch).**
```
function DISPATCH(stnu, observed_durations_stream):
    executed ← {}; current_time ← 0
    while not all events executed:
        ready ← {e : earliest-time(e) ≤ current_time and all preds executed}
        if any event in ready is controllable:
            fire next-earliest one
            executed.add(fired_event)
        else:
            // Wait for a contingent event or time advance
            (event, time) ← observed_durations_stream.next()
            current_time ← time
            executed.add(event)
        // Re-tighten distance matrix incrementally
        UPDATE-STNU(stnu, fired_event, time)
    return executed
```

**When to use it.**
- Online execution of a temporally-constrained plan
- Combining offline planning with online dispatching for missions with TOT windows

**When NOT to use it.**
- Schedule is fully fixed (no contingencies); a simple timer suffices
- Real-time guarantees needed beyond what DC provides — use formal scheduling (RT-CSP)

**See also.**
- APL §18.2 — A Dispatching Algorithm
- Muscettola, Morris & Vidal (1998) — *Reformulating temporal plans for efficient execution*, KR

##### Method: Forward-Search Temporal Planning (PDDL 2.1)

**What it solves.** Generates a temporal plan — actions with start times and durations — using forward search over states augmented with a clock and the set of currently executing actions.

**Description.** Extend the classical search node to `(state, time, executing_actions)`. Successor generation considers two cases: (a) start a new durative action by applying its *at-start* effects; (b) advance time to the next event (an executing action's end) and apply *at-end* effects. The state during an action's duration must satisfy the action's *over-all* conditions.

**Pseudocode.**
```
function TEMPORAL-FORWARD-SEARCH(s0, goal, D):
    state ← (s0, t=0, executing={})
    frontier ← priority-queue with (makespan(state), state)
    while frontier ≠ ∅:
        (_, (s, t, executing)) ← POP-MIN(frontier)
        if s ⊨ goal: return EXTRACT-PLAN
        // Option (a): start a new durative action
        for each a ∈ APPLICABLE-DURATIVE(s, t):
            s_start ← APPLY-AT-START(s, a)
            new_state ← (s_start, t, executing ∪ {(a, t + d(a))})
            PUSH(frontier, (t + d(a) + h(new_state), new_state))
        // Option (b): advance time to next event end
        if executing ≠ ∅:
            (a, end_time) ← MIN-END-TIME(executing)
            s_end ← APPLY-AT-END(s, a)
            new_state ← (s_end, end_time, executing \ {(a, end_time)})
            PUSH(frontier, (end_time + h(new_state), new_state))
    return FAILURE
```

**When to use it.**
- You can model the domain in PDDL 2.1 (durative actions with at-start / over-all / at-end)
- Plan with concurrent actions and makespan minimization
- Production temporal planners: OPTIC, TFD, POPF

**When NOT to use it.**
- Schedule-only problems (no action choices) — use pure CSP solvers
- Durations depend on continuous numeric variables — use numeric temporal planners (ENHSP-T) or hybrid systems

**See also.**
- APL §17.2 — A Hybrid Temporal Planner
- Fox & Long (2003) — *PDDL 2.1: an extension to PDDL for expressing temporal planning domains*, JAIR 20
- Benton, Coles & Coles (2012) — *Temporal planning with preferences and time-dependent continuous costs*, ICAPS — OPTIC

#### 3. Applications

##### Easy 1 — STN for a 4-vehicle coordinated strike

<span data-progress="module-7-easy-1">Encode TOT windows; check consistency; find earliest strike time.</span>

**Problem.** Four vehicles must arrive at a target within a TOT window of [T, T+30 s]. Vehicle travel times: v1 = [180, 220] s, v2 = [240, 280] s, v3 = [200, 230] s, v4 = [220, 260] s, all from staging area. They depart from staging at times t1..t4 (controllable). Constraint: each must arrive in the TOT window. Encode as STN with events {staging_start, depart_1..4, arrive_1..4, TOT_start, TOT_end}. Check consistency; if consistent, find the earliest TOT_start time.

<details>
<summary>Outline</summary>

1. Identify events: 1 staging_start, 4 depart_i, 4 arrive_i, 1 TOT_start, 1 TOT_end. Total = 11 events.
2. Constraints: depart_i ≥ staging_start; arrive_i = depart_i + travel_i (with travel as a contingent range, but here treat as controllable); TOT_end - TOT_start = 30; for each i, TOT_start ≤ arrive_i ≤ TOT_end.
3. Add a constraint that TOT_start ≥ staging_start (TOT can't start in the past).
4. Encode as a list of (i, j, l, u) tuples; run Floyd-Warshall by hand on a small subset; verify no negative cycles.
5. Read off the tightest bound on TOT_start - staging_start; that's the earliest TOT.

</details>

##### Intermediate 1 — Implement Floyd-Warshall STN consistency

<span data-progress="module-7-intermediate-1">Code STN consistency and benchmark.</span>

**Problem.** Implement Floyd-Warshall for STN consistency in Python (use NumPy for the matrix). Generate random STNs with n ∈ {5, 10, 20, 30, 40, 50} events and varying constraint density. For each (n, density) combination, generate 30 STNs; measure consistency rate and average runtime; plot runtime vs. n on a log-log scale; confirm cubic scaling.

<details>
<summary>Outline</summary>

1. Set up the n×n distance matrix with +∞ off-diagonal and 0 on diagonal.
2. Read constraints; populate d[i][j] and d[j][i] = -l_ij and u_ij.
3. Triple-loop Floyd-Warshall.
4. Check diagonal for negative entries.
5. Random STN generator: sample n events, then sample density × n × (n-1) / 2 random constraints with `l ∈ [-10, 0]` and `u ∈ [0, 10]`.
6. Run 30 instances per (n, density); time each; plot.
7. Verify slope ≈ 3 on log-log axes.

</details>

##### Intermediate 2 — PDDL 2.1 logistics with durative actions

<span data-progress="module-7-intermediate-2">Model concurrent durative actions; compare to sequential.</span>

**Problem.** Model a 3-phase logistics operation in PDDL 2.1: load (duration 10), transit (duration 60), deliver (duration 5). Two vehicles can operate concurrently. Solve with OPTIC (or another temporal planner). Compare two encodings: (a) actions forced to be sequential (one vehicle at a time), (b) actions allowed to overlap on different vehicles. Report makespan reduction.

<details>
<summary>Outline</summary>

1. Install OPTIC (`docker pull aiplan4eu/optic` is common).
2. Write the domain: types `vehicle`, `cargo`, `location`; durative actions `load`, `transit`, `deliver`.
3. Encoding (a): add a `vehicle_busy` predicate that all actions require and consume.
4. Encoding (b): remove the `vehicle_busy` global lock; instead require vehicle-specific `(free ?v)` for each action.
5. Solve both with OPTIC; record makespan.
6. Verify the concurrent plan respects per-vehicle constraints.

</details>

##### Hard 1 — STNU dynamic controllability checker

<span data-progress="module-7-hard-1">Implement DC checking; validate on small instances.</span>

**Problem.** Implement the DC checking algorithm (Morris 2014, O(n^3) variant) for STNUs in Python. Test on 20 random STNUs (n = 5..15 events, mix of controllable and contingent links). Validate by exhaustive checking on small (n ≤ 6) instances: enumerate all extreme corner cases of contingent durations and check whether a schedule exists.

<details>
<summary>Outline</summary>

1. Read the Morris (2014) paper carefully; the reduction rules are the heart of the algorithm.
2. Implement the four reduction rules: lower-case, upper-case, no-case, label-removal.
3. Iteratively apply rules until fixpoint; detect any negative cycle.
4. Random STNU generator: 20%–30% of links contingent.
5. Validation on small n: enumerate 2^k corner cases (k = number of contingent links); for each corner, check STN consistency; if any corner is inconsistent, STNU is not DC.
6. Compare your DC verdict to the exhaustive verdict on 50 small STNUs; should match 100%.
7. Benchmark runtime on larger STNUs (n = 20–50).

</details>

**Q3 Capstone:** Multi-step autonomous mission execution system:
- **Task decomposition:** HTN planner (PyHOP) decomposes mission into ordered primitive tasks
- **Temporal layer:** Encode task durations and TOT constraints as STN; check feasibility; dispatch tasks per dynamic controllability strategy
- **Execution engine:** RAE handles runtime task failures; BT layer (from Q2) executes leaf actions reactively
- **Nondeterministic recovery:** AO* generates contingent sub-plans for tasks with known failure modes
- Evaluate on 20 scenarios: mission completion rate, deadline satisfaction rate, replanning count, makespan

---

## Quarter 4 (Weeks 40–52): Robotics, Motion Planning & Emerging Topics

**Capstone Q4 (Year Capstone):** Full TAMP system for a ground robot: NL mission input → LLM → PDDL → HTN task planner → motion planner → BT executor. Integrates everything from Q1–Q3.

---

### Module 8: Motion, Manipulation & Robotics (Weeks 40–47)
*APL Ch 20–22 · LaValle (primary for §8.2–8.4) · AIMA §26*

#### 1. Introduction

##### What problems does this module solve?

Modules 1–7 reasoned about *discrete* state spaces — atoms, predicates, finite sets. Module 8 moves to *continuous* state spaces: a robot's configuration is a point in `R^n` (joint angles for an arm, x-y-θ for a ground vehicle, x-y-z-roll-pitch-yaw for an aerial vehicle). The methods in this module find collision-free paths and motions through these continuous spaces, and then integrate them with the symbolic task planning from earlier modules.

Three problem classes covered:
1. **Motion planning** — given a start configuration and a goal configuration, find a collision-free path through configuration space (C-space).
2. **Manipulation planning** — extends motion planning with the actor manipulating objects: pickup, place, grasp; involves switching between modes (free motion vs. carrying object).
3. **Task and Motion Planning (TAMP)** — the integration problem: a task planner proposes a symbolic plan (e.g., "pick block A, place on B"); a motion planner verifies whether the symbolic plan is geometrically feasible; the system iterates when it isn't.

Real defense problems that fit:
- **UGV path planning** in cluttered outdoor terrain
- **UAV 3D navigation** through urban environments
- **Robotic EOD** — pick up and dispose of objects
- **Manipulation in confined spaces** — vehicle maintenance, internal inspections
- **Multi-robot coordination** — multiple UGVs sharing a workspace

##### How the methods are organized

```
Motion, Manipulation, Robotics
├── C-space fundamentals
│   ├── C-space, C-obstacle, C-free, DOF
│   ├── Holonomic vs. non-holonomic
│   └── Forward and inverse kinematics
├── Motion planning
│   ├── Exact (Voronoi, cell decomposition) — low-dim only
│   ├── Potential fields — fast but local-minima prone
│   ├── Sampling-based (PRM, RRT, RRT*) — high-dim, probabilistically complete
│   └── Optimization-based (CHOMP, TrajOpt) — smooth trajectories
├── Manipulation planning
│   ├── Grasp planning
│   └── Transit / transfer planning
└── Task and Motion Planning (TAMP)
    ├── PDDLStream — alternating symbolic plan + geometric sampling
    └── Hierarchical TAMP
```

Choosing among them:
- Low-dim (≤ 3): exact methods or grid search
- Moderate dim (4–6): PRM or RRT
- High dim (6+, manipulators): RRT*, BIT*, or optimization-based
- Smooth dynamics-feasible trajectories: optimization-based (CHOMP, TrajOpt)
- Symbolic + geometric integration: TAMP (PDDLStream)

##### Nomenclature

| Term | Meaning |
|---|---|
| Configuration | A point in C-space — the full state of the robot's geometry |
| C-space | Configuration space — the manifold of all configurations |
| C-free | Subset of C-space without collisions |
| C-obstacle | Subset of C-space where the robot is in collision |
| DOF | Degrees of Freedom — dimension of C-space |
| Holonomic | All velocities directly controllable (e.g. omni-wheel robot) |
| Non-holonomic | Velocity constraints prevent some motions (car: can't slide sideways) |
| Forward kinematics | Joint angles → end-effector pose |
| Inverse kinematics | End-effector pose → joint angles |
| Steering function | "Move toward q_rand from q_near" — how RRT extends |
| Probabilistic completeness | As samples → ∞, finds a path if one exists |
| Asymptotic optimality | As samples → ∞, finds the optimal path (RRT*) |

##### Math prerequisites
- Linear algebra (rotation matrices, homogeneous transforms)
- Calculus (gradients for optimization-based motion planning)
- Probability (sampling distributions for PRM/RRT)
- Topology basics (C-space connectedness)

#### 2. Methods

##### Method: Probabilistic Roadmap (PRM)

**What it solves.** Builds a reusable graph of collision-free configurations and connections. Once built, the roadmap can answer many (start, goal) queries quickly.

**Description.** Two phases. **Build:** sample N random configurations from C-space; reject those in collision; for each sample, connect to its k nearest neighbors with collision-free straight-line edges. **Query:** given (q_start, q_goal), connect each to the roadmap by trying to link to nearest neighbors, then run a graph search (A* / Dijkstra) on the roadmap.

**Pseudocode 8.1 — Probabilistic Roadmap (PRM)**
```
function PRM-BUILD(C_free, K, N):
    // Phase 1: Build roadmap
    G ← (V={}, E={})
    for i = 1..N:
        q ← SAMPLE(C_free)      // uniform random sample in C-free
        V ← V ∪ {q}
        neighbors ← K-NEAREST(q, V \ {q})
        for each q_near in neighbors:
            if COLLISION-FREE-PATH(q, q_near):
                E ← E ∪ {(q, q_near, dist(q, q_near))}
    return G

function PRM-QUERY(G, q_start, q_goal, C_free):
    // Phase 2: Connect query points and search
    for q in {q_start, q_goal}:
        neighbors ← K-NEAREST(q, G.V)
        for q_near in neighbors:
            if COLLISION-FREE-PATH(q, q_near):
                G.V ← G.V ∪ {q}; G.E ← G.E ∪ {(q, q_near)}
    return ASTAR(G, q_start, q_goal)
```

**Probabilistic completeness.** Under mild assumptions (C-free is open and connected, samples are dense in C-free), PRM finds a path (if one exists) with probability approaching 1 as N → ∞. Probability of failure decreases exponentially with N in the dispersion of the sample set.

**When to use it.**
- **Multi-query** scenarios — same C-space, many different (start, goal) pairs
- Moderate dimensionality (~6 DOF)
- C-free is a single connected region

**When NOT to use it.**
- Single-query problems — RRT is more efficient
- C-space changes between queries — must rebuild roadmap
- Very high dimension (> ~12) — sampling becomes prohibitive

**See also.**
- LaValle (2006) §5.4 — *Sampling-based motion planning* (in `references/lavalle_planning_algorithms.pdf`)
- Kavraki, Švestka, Latombe & Overmars (1996) — *Probabilistic roadmaps for path planning in high-dimensional configuration spaces*, IEEE TRA 12
- OMPL (Open Motion Planning Library) — production sampling-based planner library

##### Method: Rapidly-exploring Random Tree (RRT)

**What it solves.** Single-query motion planning. Grows a tree from the start configuration outward toward the goal. Fast, simple, probabilistically complete.

**Description.** Repeatedly: sample a random configuration (with small bias toward the goal); find the nearest node in the tree; "steer" toward the sampled point by a small step size; if the steering edge is collision-free, add the new node and edge to the tree. Stop when the tree reaches the goal.

**Pseudocode 8.2 — RRT (Rapidly-Exploring Random Tree)**
```
function RRT(q_start, q_goal, C_free, max_iter, step_size):
    T ← {q_start}
    for i = 1..max_iter:
        q_rand ← SAMPLE(C_free)  // or q_goal with probability p_goal
        q_near ← NEAREST(T, q_rand)
        q_new  ← STEER(q_near, q_rand, step_size)  // extend toward q_rand
        if COLLISION-FREE(q_near, q_new):
            T ← T ∪ {q_new}; ADD-EDGE(T, q_near, q_new)
            if dist(q_new, q_goal) < goal_radius:
                return EXTRACT-PATH(T, q_start, q_new) + [q_goal]
    return FAILURE
```

**When to use it.**
- Single-query (one (start, goal) pair)
- High dimensional state spaces (6+ DOF)
- C-space with narrow passages (RRT's Voronoi bias helps explore them)

**When NOT to use it.**
- Multi-query — use PRM
- Need asymptotic optimality — use RRT*
- Smooth or dynamics-feasible trajectories required — use TrajOpt or CHOMP

**See also.**
- LaValle (2006) §5.5 — Rapidly Exploring Dense Trees
- LaValle (1998) — *Rapidly-exploring random trees: A new tool for path planning*, technical report
- LaValle & Kuffner (2001) — *Randomized kinodynamic planning*, IJRR

##### Method: RRT* (Asymptotic Optimality)

**What it solves.** Like RRT, but converges to an optimal path as the number of samples grows. The cost: more work per sample (a rewiring step).

**Description.** Same outline as RRT, with two additions: (a) **best-parent selection** — instead of attaching `q_new` to `q_near`, attach it to the lowest-cost neighbor within radius r; (b) **rewire** — after adding `q_new`, check whether any nearby node would have a lower-cost path through `q_new` and rewire if so. Radius r shrinks with the number of nodes to maintain asymptotic-optimality guarantees.

**Pseudocode 8.3 — RRT* (Asymptotically Optimal)**
```
function RRT-STAR(q_start, q_goal, C_free, max_iter, step_size, r):
    T ← {q_start}; cost ← {q_start: 0}
    for i = 1..max_iter:
        q_rand ← SAMPLE(C_free)
        q_near ← NEAREST(T, q_rand)
        q_new  ← STEER(q_near, q_rand, step_size)  // extend toward q_rand
        if COLLISION-FREE(q_near, q_new):
            // RRT* addition: rewire through best neighbor
            Q_near ← NEAR(T, q_new, r)  // all nodes within radius r
            q_min ← argmin_{q ∈ Q_near} cost[q] + dist(q, q_new)
            if COLLISION-FREE(q_min, q_new):
                T ← T ∪ {q_new}; ADD-EDGE(T, q_min, q_new)
                cost[q_new] ← cost[q_min] + dist(q_min, q_new)
                // Rewire: check if q_new offers better path to neighbors
                for q' in Q_near:
                    if cost[q_new] + dist(q_new, q') < cost[q']:
                        REWIRE(T, q', q_new)
                        cost[q'] ← cost[q_new] + dist(q_new, q')
    return BEST-GOAL-PATH(T, q_goal)
```

**Asymptotic optimality.** RRT* converges to the optimal path cost as iterations → ∞. RRT converges to *a* path but not necessarily an optimal one.

**When to use it.**
- Quality of the path matters (length, energy, smoothness)
- Single-query, high-dim
- You have computation budget for the rewiring step

**When NOT to use it.**
- First feasible path is enough — RRT is faster
- Very tight budget — RRT* spends more per iteration

**See also.**
- Karaman & Frazzoli (2011) — *Sampling-based algorithms for optimal motion planning*, IJRR 30 — RRT* paper
- LaValle (2006) §5.6 — Sampling-based optimal planning

##### Method: PDDLStream — Task and Motion Planning

**What it solves.** Combines symbolic task planning (Module 1) with geometric motion / grasp planning. Solves problems like "stack 5 blocks in order" — the symbolic plan picks the order; the motion planner verifies each step is geometrically feasible; if not, the system replans.

**Description.** Encode the domain in PDDL with *streams* — sub-procedures that produce values (e.g., a `sample_grasp` stream generates valid grasp configurations). The planner alternates: solve a symbolic plan ignoring geometry; for each action needing geometric values, call the relevant stream to get them; if any stream fails for an action, mark that action infeasible and replan symbolically with the constraint added.

**Pseudocode 8.4 — PDDLStream (TAMP, sketch)**
```
function PDDLSTREAM(domain, problem, stream_map):
    // stream_map: maps stream names to geometric samplers
    // Alternate between symbolic planning and stream sampling
    plan ← None
    while plan is None or not GEOMETRICALLY-FEASIBLE(plan, stream_map):
        plan ← SYMBOLIC-PLAN(domain, problem)  // Fast-Downward or similar
        if plan is None: return FAILURE
        // Check each action's geometric preconditions
        for step in plan:
            if not FEASIBLE(step):
                // Call the stream sampler to generate a certificate (pose, grasp, etc.)
                result ← CALL-STREAM(stream_map[step.stream], step.inputs)
                if result is None:
                    // Add infeasibility constraint to problem; replan
                    problem ← ADD-FACT(problem, INFEASIBLE(step))
                    plan ← None; break
                else:
                    problem ← ADD-FACT(problem, result)
    return plan
```

**When to use it.**
- Manipulation problems with both task structure and geometric constraints
- Pick-and-place, multi-step assembly, mobile manipulation
- You have a PDDL background from Module 1

**When NOT to use it.**
- Pure motion planning — use RRT* directly
- Pure task planning — use Module 1's planners
- Very high-dim geometric problems where sampling each stream is too expensive

**See also.**
- Garrett, Lozano-Pérez & Kaelbling (2020) — *PDDLStream: Integrating symbolic planners and blackbox samplers* (in `references/garrett2020_pddlstream.pdf`)
- APL §21.3 — Task, Motion, and Manipulation Planning
- Toussaint et al. — *Logic-geometric programming* — alternative TAMP framework

#### 3. Applications

##### Easy 1 — Compute C-space obstacle for a 2-DOF arm

<span data-progress="module-8-easy-1">Sketch C-free; find shortest path by inspection.</span>

**Problem.** Consider a planar 2-DOF arm with links of length 1 and 0.8. Its base is at the origin; θ_1 ∈ [-π, π] is the shoulder angle and θ_2 ∈ [-π, π] is the elbow angle (relative to upper link). One rectangular obstacle exists: 1.5 ≤ x ≤ 2.0, 0.5 ≤ y ≤ 1.5. Compute (approximately, by sampling) the C-obstacle in the 2D C-space; sketch C-free; identify a shortest path from `(θ_1, θ_2) = (0, 0)` to `(π/2, 0)` by inspection.

<details>
<summary>Outline</summary>

1. Write the forward kinematics: end-effector `x = cos(θ_1) + 0.8 * cos(θ_1 + θ_2)`, similarly for y.
2. Discretize C-space (e.g., 100×100 grid over (θ_1, θ_2)).
3. For each grid point, check whether either link crosses the obstacle. Use line-segment intersection.
4. Plot C-space with collision points marked.
5. Identify C-free regions; trace a path from start to goal that stays in C-free.
6. The arm has to bend around the obstacle — the path is not a straight line in C-space.

</details>

##### Easy 2 — Trace 3 RRT iterations by hand

<span data-progress="module-8-easy-2">Watch the tree grow.</span>

**Problem.** Consider a 2D point robot in a 10×10 workspace with one rectangular obstacle at (4–6, 4–6). q_start = (1, 1), q_goal = (9, 9). Step size 1.5. Goal bias 0.1. Trace 3 RRT iterations using the seed-sampled points: tick 1 sample `(5, 8)`; tick 2 sample `(8, 3)`; tick 3 sample `(9, 9)` (the goal-bias hit). Show the tree after each iteration.

<details>
<summary>Outline</summary>

1. Iteration 1: `q_rand = (5, 8)`. `q_near = (1, 1)` (only node). Steer toward (5, 8) by step 1.5; `q_new ≈ (1.84, 2.47)`. No collision. Add node and edge.
2. Iteration 2: `q_rand = (8, 3)`. Nearest is (1.84, 2.47). Steer; `q_new ≈ (3.34, 2.59)`. No collision. Add.
3. Iteration 3: `q_rand = (9, 9)`. Nearest is (3.34, 2.59). Steer; `q_new ≈ (4.51, 3.51)`. Check whether the edge from (3.34, 2.59) to (4.51, 3.51) crosses the obstacle (4–6, 4–6). If yes, reject; otherwise add.
4. Draw the tree after each iteration; show start, goal, obstacle, tree nodes and edges.

</details>

##### Intermediate 1 — Implement PRM for a 2-DOF arm

<span data-progress="module-8-intermediate-1">Build PRM; compare to grid search.</span>

**Problem.** Implement PRM in Python for a 2-DOF planar arm (use matplotlib for visualization). Build a roadmap with N = 500 samples and k = 10 nearest neighbors. Run 20 random (start, goal) queries; record path quality (length) and nodes explored vs. a baseline grid A* search on a 100×100 discretization of C-space. Plot the roadmap, a sample path, and the comparison table.

<details>
<summary>Outline</summary>

1. Implement the 2-DOF arm forward kinematics and a `collides(theta_1, theta_2)` collision-check.
2. Sample N configurations uniformly in [-π, π]^2; reject collisions.
3. For each sample, connect to k nearest neighbors via straight-line steering; check collision-free.
4. For 20 random (start, goal) pairs, query the roadmap with A*.
5. Implement a baseline: grid C-space at 100×100 resolution; A* over the 4- or 8-connected grid.
6. Compare path length and nodes explored.
7. Visualize one example path in both C-space and workspace.

</details>

##### Intermediate 2 — Implement RRT and RRT*; benchmark

<span data-progress="module-8-intermediate-2">Side-by-side; show RRT* asymptotic optimality.</span>

**Problem.** Implement RRT and RRT* in Python. Benchmark on 50 random 2D environments (random obstacle placement). For each environment, run both with budgets ∈ {500, 1000, 2000, 5000} iterations. Plot final path cost vs. iteration count for both (mean ± std over 50 environments). Confirm RRT* asymptotically converges to the optimal cost (compute optimal via dense grid A* as ground truth).

<details>
<summary>Outline</summary>

1. Implement a 2D environment with random rectangular obstacles (10–20 per env).
2. Implement RRT per pseudocode 8.2.
3. Implement RRT* per pseudocode 8.3 with shrinking radius `r(n) = γ * (log n / n)^(1/2)` (Karaman-Frazzoli formula for 2D).
4. Compute ground-truth optimal via 200×200 grid A* on each env.
5. Run RRT and RRT* with each budget on each env; record final path cost.
6. Plot cost vs. iterations (log x); shade ±1 std.
7. Confirm the RRT* curve approaches the ground-truth optimum; RRT plateaus above it.

</details>

##### Hard 1 — PDDLStream for tabletop block stacking

<span data-progress="module-8-hard-1">Build a small TAMP system with collision-aware stacking.</span>

**Problem.** Implement a TAMP system using PDDLStream and a 2D collision checker for tabletop manipulation: 5 blocks, 3 target locations, build a tower in a specified order. Use a streams interface to generate valid grasps and placements. Solve problems of increasing depth (build heights 1, 2, 3, 4, 5); report symbolic-plan count, geometric-call count, and total time.

<details>
<summary>Outline</summary>

1. Define the PDDL domain: types `block`, `location`, `pose`; predicates `at`, `on`, `clear`, `holding`, `at_pose`; actions `pickup`, `place`, `stack`.
2. Define streams: `sample_grasp(block)` → grasp poses; `sample_placement(block, location)` → placement poses; `sample_collision_free_motion(start, end)` → motion existence.
3. Implement a 2D scene with rectangular blocks; collision checker tests bounding-box overlap.
4. Use PDDLStream (or a hand-rolled equivalent) to alternate symbolic planning and stream calls.
5. Solve build heights 1..5; record metrics.
6. Visualize a successful 5-block tower.

</details>

##### Hard 2 — Integrate RRT* with HTN for a UGV route-clearance task

<span data-progress="module-8-hard-2">Hierarchy + geometric motion planning end-to-end.</span>

**Problem.** A UGV must clear a route from A to B. High-level task `clear-route(A, B)` decomposes (HTN) into: `navigate(A → checkpoint_1)`, `inspect(checkpoint_1)`, `navigate(checkpoint_1 → checkpoint_2)`, `inspect(checkpoint_2)`, `navigate(checkpoint_2 → B)`, `report`. Each `navigate(P → Q)` calls RRT* in a 2D map with random obstacles. Implement end-to-end; run 20 scenarios; report mission success rate and average makespan.

<details>
<summary>Outline</summary>

1. Define the HTN (PyHOP); compound task `clear-route(A, B)` with one method.
2. Implement `inspect(checkpoint)` and `report` as fast primitives.
3. For `navigate(P, Q)`, call your RRT* implementation; if it fails, the mission fails.
4. Generate 20 maps with random rectangular obstacles; place 2 random checkpoints between A and B.
5. Run the full pipeline; record success rate, total time, RRT* iteration count per nav segment.
6. Visualize one mission with the path drawn through the map.

</details>

---

### Module 9: Advanced Topics — LLMs, Perception & Goal Reasoning (Weeks 48–51)
*APL Ch 23–24 · LLM+planning survey paper*

#### 1. Introduction

##### What problems does this module solve?

The final module covers three loosely related topics that are too recent for full chapter treatment but too important to skip: (a) using **Large Language Models** as components in planning systems, (b) **perception and information gathering** as part of acting, and (c) **goal reasoning** — how does an actor manage its own goals over time, including adopting, dropping, and reprioritizing them.

These topics share a common theme: **moving beyond the closed-world assumption** that has been implicit since Module 0. Until now, the planner knew the domain, the goal, and the state. In real defense systems, all three may be uncertain or change: operators may give vague NL instructions (LLM translation needed), sensors may produce ambiguous observations (perception), and missions may evolve (goal reasoning).

Problems this module addresses:
- **Operator NL interfaces** — an operator says "patrol sector 3 then resupply at the FOB"; the system must translate to a formal plan.
- **State estimation from imperfect sensors** — what the actor *thinks* the state is may differ from reality; planning must hedge against this.
- **Information-gathering actions** — sometimes the best action is to look or scan, not to act on the world.
- **Multi-goal trade-offs** — when does an actor switch from one goal to another?
- **Plan monitoring** — detecting plan failure early and replanning before things go wrong.

##### How the methods are organized

```
Advanced Topics
├── LLMs in planning
│   ├── LLM as planner (zero-shot, unreliable)
│   ├── LLM as NL→PDDL translator (paired with symbolic planner — reliable)
│   └── LLM as heuristic / explanation generator
├── Perceiving & Information Gathering
│   ├── State estimation (Bayes filter, particle filter)
│   └── Information-gathering as deliberate action (active perception)
└── Goal Reasoning
    ├── Goal lifecycle (formulate, select, achieve, abandon)
    └── Plan monitoring & anomaly detection
```

##### Nomenclature

| Term | Meaning |
|---|---|
| LLM | Large Language Model (GPT-4, Claude, etc.) — neural network that generates text |
| In-context learning | LLM "learning" from examples in its prompt, without weight updates |
| NL→PDDL | Translating a natural-language description to a PDDL problem |
| Hallucination | LLM produces a syntactically valid but incorrect (or fabricated) output |
| Belief state | Probability distribution over true world states (from Module 3) |
| Active perception | An action whose goal is to gather information, not change the world |
| Goal lifecycle | The phases a goal goes through: formulated, selected, planned-for, executed, achieved or abandoned |
| Plan monitor | A runtime check that compares observed state to expected state |

##### Math prerequisites
- Probability and Bayesian inference (for perception)
- Information theory basics (entropy, KL divergence — for information-gathering)
- Familiarity with LLM API calls (no deep ML required)

#### 2. Methods

##### Method: LLM + Symbolic Planner Pipeline

**What it solves.** Combines an LLM's natural-language understanding with a classical symbolic planner's correctness guarantees. The LLM handles NL→PDDL translation; the symbolic planner produces a guaranteed-valid plan; the LLM translates the plan back to NL for operator review.

**Description.** Four phases: (1) **Translate** — prompt the LLM with the domain PDDL and an NL task description; it generates a PDDL `(problem ...)` block. (2) **Validate** — run a PDDL parser; if invalid, prompt the LLM with the error and ask for repair. (3) **Plan** — call a symbolic planner (Fast Downward, OPTIC, etc.) on the (domain, problem) pair. (4) **Explain** — prompt the LLM to translate the plan back to NL for the operator. If the planner returns failure, prompt the LLM to diagnose (goal unreachable? initial state wrong?).

**Pseudocode.**
```
function LLM-PDDL-PLANNER(nl_task, domain_pddl, planner, llm):
    // Step 1: Translate
    prompt ← BUILD-PROMPT(nl_task, domain_pddl, few_shot_examples)
    pddl_problem ← llm.complete(prompt)

    // Step 2: Validate (with one repair attempt)
    err ← PARSE(pddl_problem)
    if err ≠ NONE:
        pddl_problem ← llm.complete(REPAIR-PROMPT(pddl_problem, err))
        err ← PARSE(pddl_problem)
        if err ≠ NONE: return ("PARSE_FAILED", err)

    // Step 3: Plan
    plan ← planner.solve(domain_pddl, pddl_problem, timeout=60s)
    if plan = FAILURE:
        diag ← llm.complete(DIAGNOSE-PROMPT(domain_pddl, pddl_problem))
        return ("PLAN_FAILED", diag)

    // Step 4: Explain
    nl_plan ← llm.complete(EXPLAIN-PROMPT(plan, nl_task))
    return ("OK", plan, nl_plan)
```

**When to use it.**
- Operator-in-the-loop systems where NL input is desired
- Planning quality must be guaranteed (LLM alone hallucinates)
- The PDDL domain is stable; only problems change per task

**When NOT to use it.**
- The LLM cannot reliably produce valid PDDL for your domain — improve prompts or fall back to forms
- Latency is critical — LLM API calls add seconds
- Air-gapped environments where no LLM is available

**See also.**
- LLM+planning survey (in `references/llmplus_planning_survey.pdf`)
- Liu et al. (2023) — *LLM+P: Empowering large language models with optimal planning*, arXiv
- Valmeekam et al. (2023) — *On the planning abilities of large language models*, NeurIPS — critical evaluation
- Singh et al. (2023) — *ProgPrompt: Generating situated robot task plans using large language models*, ICRA

##### Method: Plan Monitoring and Anomaly Detection

**What it solves.** Detects plan failure at execution time before it cascades. Without monitoring, an actor might continue executing a plan whose preconditions have silently been violated.

**Description.** Maintain an *expected state* trajectory predicted from the plan and the domain model. At each tick, compare the observed state to the expected state; compute a *divergence* metric (e.g., L1 distance on numeric fluents, symmetric difference on Boolean atoms). When divergence exceeds a threshold, classify the anomaly: minor → continue; major → replan; critical → abort.

**Pseudocode.**
```
function PLAN-MONITOR(plan, domain, sensor, tolerance, abort_threshold):
    expected ← INITIAL-STATE(plan)
    for step in plan:
        EXECUTE(step)
        observed ← sensor.observe()
        expected ← PROGRESS(expected, step, domain)
        div ← DIVERGENCE(observed, expected)
        if div > abort_threshold:
            return ("ABORT", step, div, observed)
        if div > tolerance:
            return ("REPLAN", step, div, observed)
        expected ← observed   // accept observation as ground truth
    return ("SUCCESS", None, 0, expected)
```

**When to use it.**
- Long-horizon plans where small errors accumulate
- Stochastic or noisy environments
- Production systems requiring observability

**When NOT to use it.**
- Deterministic environment with perfect sensors — monitoring is redundant
- Action effects are themselves stochastic in a way the domain model captures — use POMDP belief tracking

**See also.**
- APL §24.2 — Monitoring
- Fritz & McIlraith (2007) — *Monitoring plan optimality during execution*, ICAPS
- Pettersson (2005) — *Execution monitoring in robotics: A survey*, Robotics and Autonomous Systems 53

##### Method: Information-Gathering as Deliberate Action

**What it solves.** When the actor doesn't know enough to act, planning a sensing action (look, scan, ping) becomes a first-class choice. POMDPs (Module 3) provide the foundation; the practical methods here build on top.

**Description.** Augment the action space with sensing actions whose effects are *observations*, not world-state changes. The "value" of a sensing action is the expected reduction in uncertainty (entropy of the belief state). At each decision point, the actor compares: should I act on the world now, or first reduce my uncertainty? POMCP (Module 3) does this automatically by treating belief-state branches as part of MCTS.

**Pseudocode (sketch — entropy-driven greedy).**
```
function CHOOSE-NEXT-ACTION(belief, world_actions, sensing_actions):
    // Compare expected immediate-reward of world actions
    // with expected information-gain of sensing actions
    best_world_action  ← argmax_a EXPECTED-REWARD(belief, a)
    best_sense_action  ← argmax_s EXPECTED-ENTROPY-REDUCTION(belief, s)
    if INFO-VALUE(best_sense_action) > REWARD-VALUE(best_world_action):
        return best_sense_action
    else:
        return best_world_action

function EXPECTED-ENTROPY-REDUCTION(belief, sense_a):
    h_before ← entropy(belief)
    h_after ← E_{obs}[ entropy(BAYES-UPDATE(belief, sense_a, obs)) ]
    return h_before - h_after
```

**When to use it.**
- Partial observability with explicit sensors
- Multi-modal sensing (which sensor to use when)
- Active search problems (find a target in an unknown environment)

**When NOT to use it.**
- Sensing is continuous and always-on (no decision to make)
- The cost of sensing is negligible — just do it always

**See also.**
- APL §24.1 — Perceiving and Information Gathering
- Kaelbling, Littman & Cassandra (1998) — *Planning and acting in partially observable stochastic domains*, AIJ 101 — foundational POMDPs
- Thrun, Burgard & Fox (2005) — *Probabilistic Robotics* — Bayes filter, particle filter for state estimation

#### 3. Applications

##### Easy 1 — Prompt an LLM with a 5-step UAV mission; catalog failures

<span data-progress="module-9-easy-1">Examine LLM-as-planner failure modes.</span>

**Problem.** Pick an LLM (Claude, GPT-4) and prompt it with a 5-step UAV mission in plain English (no PDDL): "Take off from base. Fly to point Alpha. Take 3 photos. Fly to point Bravo. Take 3 photos. Return to base. Output the plan as a numbered list with preconditions for each step." Verify the generated plan step-by-step: are preconditions correct? Is the ordering valid? Did the LLM hallucinate any actions or objects? Catalog 3 specific failure modes you observe, with quotes from the LLM output.

<details>
<summary>Outline</summary>

1. Write the prompt with the mission description and an explicit format requirement.
2. Try 3–5 different phrasings (e.g., "preconditions" vs. "what must be true beforehand") to see how robust the LLM is.
3. For each output, manually check each step: is the precondition correct given prior steps?
4. Common failure modes: (a) preconditions left implicit ("if you have fuel" — when fuel was never mentioned); (b) wrong ordering (returning before photos); (c) hallucinated actions ("calibrate camera" when not in domain).
5. Write a 1-page mini-report documenting 3 failures with quotes.

</details>

##### Intermediate 1 — Implement the LLM+PDDL pipeline

<span data-progress="module-9-intermediate-1">Build NL→PDDL→plan→NL end-to-end.</span>

**Problem.** Implement the LLM+PDDL pipeline (pseudocode 9.1) using the Claude API. Use your Module 1 cargo-transport PDDL domain. Test on 15 NL mission descriptions of varying complexity. Measure: (a) PDDL parse rate (% of generations that parse); (b) plan validity rate (% that produce a valid plan); (c) error categories on failures.

<details>
<summary>Outline</summary>

1. Set up `anthropic` Python client; ensure API key is configured (do *not* commit it).
2. Build a system prompt that includes the full domain PDDL and 2–3 few-shot NL→problem examples.
3. Implement the four-phase pipeline. Use a PDDL parser (e.g., `pddl` package on PyPI) for validation.
4. Compose 15 NL mission descriptions: 5 easy (1–2 objects), 5 medium (3–5 objects), 5 hard (with implicit constraints).
5. Run all 15 through the pipeline; record parse success, plan validity, and timing.
6. Categorize failures: parse errors, unsolvable problems, semantically wrong problems.
7. Report aggregate metrics and a per-mission table.

</details>

##### Hard 1 — Add plan monitoring to the Q3 capstone

<span data-progress="module-9-hard-1">Wire monitoring + replanning trigger.</span>

**Problem.** Add plan monitoring (pseudocode 9.2) to your Q3 capstone (HTN + temporal + BT executor). Implement state divergence with a configurable tolerance. Trigger HTN replanning when divergence exceeds tolerance. Measure: (a) false-positive replan rate (replans triggered without actual problems); (b) detection latency (ticks from anomaly onset to replan trigger); (c) end-to-end mission success rate with monitoring enabled vs. disabled.

<details>
<summary>Outline</summary>

1. Extend your Q3 capstone's BT executor with a `monitor` subtree that runs in parallel with the main behavior.
2. The monitor predicts the expected state at each tick (using the HTN's primitive action schemas).
3. Implement a divergence metric: count of mismatched atoms.
4. Add two thresholds: tolerance (trigger replan) and abort_threshold (trigger abort).
5. Run 30 randomized scenarios with synthetic anomalies injected at random times.
6. Compare with-monitoring vs. without on (a) end-to-end success rate, (b) replan count per mission, (c) detection latency.
7. Tune the tolerance to minimize false positives while detecting genuine anomalies.

</details>

---

### Week 52: Year Capstone Integration

**Capstone Q4 / Year-End Project:** Full-stack autonomous task planning system.

**System architecture:**
```
[Operator NL Input]
        ↓
[LLM → PDDL problem instance]  (Module 9)
        ↓
[HTN Task Planner]  (Module 2: PyHOP)
        ↓
[Temporal Feasibility Check]  (Module 7: STN)
        ↓
[TAMP: PDDLStream + RRT*]  (Module 8)
        ↓
[BT Execution Layer]  (Module 4A/4B: your tick engine)
  ├── Condition nodes: state checks + sensor monitoring
  ├── Action nodes: motion primitives + task commands
  └── Recovery fallbacks: RAE-style re-refinement  (Module 6)
        ↓
[Plan Monitor + Anomaly Detection]  (Module 9)
        ↓
[Replanning trigger → HTN replanner]
```

**Evaluation across 25 randomized scenarios:**
1. End-to-end success rate (NL input → mission complete)
2. Plan validity rate (LLM→PDDL step)
3. Motion planning success rate and path cost
4. BT execution completion rate under 3 failure injection rates (5%, 15%, 30%)
5. Replanning frequency and latency
6. Overall wall-clock time vs. scenario complexity

**Reflection prompt:** After completing the year, write a 1-page technical assessment of how the formal concepts in this course connect to (or diverge from) your production system's architecture. Identify the 3 most impactful changes you would make based on what you've learned.

---

## Quarterly Milestone Summary

| Quarter | Core Topics | Capstone Output |
|---|---|---|
| Q1 (Wk 1–13) | Foundations, Classical Planning | PDDL logistics planner with A* + learned heuristic + online replanning |
| Q2 (Wk 14–26) | HTNs, Probabilistic Models, BT Foundations | HTN + BT execution layer + probabilistic route selection |
| Q3 (Wk 27–39) | BT Synthesis, Nondeterminism, Refinement, Temporal | Mission execution system: temporal dispatch + RAE + BT execution + AO* recovery |
| Q4 (Wk 40–52) | Motion Planning, TAMP, LLMs + Goal Reasoning | Full TAMP pipeline: NL → PDDL → HTN → STN → PDDLStream → BT executor |

---

## Recommended Study Pace

- **Weekdays:** 1 hour/day reading + working through pseudocode
- **Weekends:** 3–4 hours/day on implementation exercises and projects
- **Each module:** ~2–3 weeks; applications take longer than the reading
- **Quarterly capstones:** Reserve the final 2 weeks of each quarter for integration and evaluation
