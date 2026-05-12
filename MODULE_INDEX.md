# Course Module Index

## 1. Modules

| Module | Description | Source material |
|---|---|---|
| **Module 0 — Course Foundations** | Actor model, environment taxonomy (PEAS, AIMA dimensions), foundational logic (atom, predicate, fluent, ground action), state-transition systems Σ = ⟨S, A, E, γ⟩, graph search primitives | [APL Ch 1](references/apl.pdf) (Introduction); [AIMA Ch 1–2](references/Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf) (Intelligent Agents) |
| **Module 1 — Deterministic Planning** | Classical planning under STRIPS / PDDL: forward A* with delete-relaxation heuristics (h⁺, h_add, h_max, hFF), backward regression, partial-order plan-space planning, action-model learning (LOCM) | [APL Ch 2–4](references/apl.pdf) (Deterministic Representation, Planning, Learning Deterministic Models); [AIMA Ch 3 & Ch 11](references/Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf) (Search; Automated Planning) |
| **Module 2 — Hierarchical Task Networks** | Total- and partial-order forward decomposition (TFD, PFD), reactive HTN execution, learning HTN methods from demonstration (LIHTN); SHOP/PyHOP-style planning | [APL Ch 5–7](references/apl.pdf) (HTN Representation, Acting with HTNs, Learning HTN Methods); [AIMA §11.4](references/Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf) (Hierarchical Planning) |
| **Module 3 — Probabilistic Models & RL** | MDPs and POMDPs; dynamic programming (value iteration, policy iteration); model-free RL (Q-learning, SARSA); MCTS/UCT; deep RL (DQN); policy gradient (REINFORCE) | [APL Ch 8–10](references/apl.pdf) (Probabilistic Representation, Planning with Probabilistic Models, Reinforcement Learning); [AIMA Ch 17](references/Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf) (Making Complex Decisions); [Sutton & Barto Ch 4, 6, 13](references/sutton_barto_rl_2020.pdf) (DP; TD Learning; Policy Gradient) |
| **Module 4A — Behavior Trees: Foundations** | BT node semantics (Sequence, Fallback, Parallel, Action, Condition, Decorators), tick engine, memoryless vs. memory nodes, design patterns, formal execution model | [APL §11.3](references/apl.pdf) (Behavior Trees); [Colledanchise & Ögren §1–§5](references/colledanchise_ogren_behavior_trees.pdf) (Introduction, classical formulations, modular BTs, design principles) |
| **Module 4B — BTs: Synthesis & Planning** | Backchained BT synthesis from goal specifications; converting nondeterministic policies to BTs; correctness by construction | [APL §12.5](references/apl.pdf) (Generating Behavior Trees); [Colledanchise & Ögren §6–§7](references/colledanchise_ogren_behavior_trees.pdf) (BT extensions; BT synthesis) |
| **Module 5 — Nondeterministic Models** | Strong / weak / strong-cyclic solutions; AND/OR graph search (AO*); determinization; symbolic / BDD-based planning; Petri nets for concurrency | [APL Ch 11–13](references/apl.pdf) (Acting with Nondeterministic Models, Planning with Nondeterministic Models, Learning Nondeterministic Models); [AIMA §4.3](references/Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf) (Search with Nondeterministic Actions) |
| **Module 6 — Hierarchical Refinement** | Refinement Acting Engine (RAE); UPOM — UCT-based method-selection planner; learning a method-scorer DNN from RAE rollouts | [APL Ch 14–16](references/apl.pdf) (Acting with Hierarchical Refinement, Hierarchical Refinement Planning, Learning Hierarchical Refinement Models) |
| **Module 7 — Temporal Models** | Simple Temporal Networks (STN) and consistency checking (Floyd-Warshall); STN with Uncertainty (STNU); dynamic controllability; STNU dispatching; PDDL 2.1 forward-search temporal planning | [APL Ch 17–19](references/apl.pdf) (Temporal Representation and Planning, Acting with Temporal Controllability, Learning for Temporal Acting and Planning) |
| **Module 8 — Motion, Manipulation & Robotics** | Configuration space; sampling-based motion planners (PRM, RRT, RRT*); task-and-motion planning (TAMP) via PDDLStream | [APL Ch 20–22](references/apl.pdf) (Motion and Manipulation Actions, Task and Motion Planning, Learning for Movement Actions); [LaValle §5.4–§5.6](references/lavalle_planning_algorithms.pdf) (Sampling-Based Motion Planning); [AIMA Ch 26](references/Artificial-Intelligence-A-Modern-Approach-4th-Edition-1-compressed.pdf) (Robotics); [PDDLStream paper](references/garrett2020_pddlstream.pdf) |
| **Module 9 — LLMs, Perception & Goal Reasoning** | LLM + symbolic-planner hybrid pipelines; plan monitoring and anomaly detection; information-gathering actions and active perception | [APL Ch 23–24](references/apl.pdf) (Large Language Models for Acting and Planning, Perceiving, Monitoring, and Goal Reasoning); [Wang et al. — DEPS](references/llmplus_planning_survey.pdf) |
| **Year Capstone** | Full TAMP system: NL → LLM → PDDL → HTN → STN feasibility → motion planning → BT executor → plan monitor → replanner | Integrates all of the above |

---

## 2. References

1. **Acting, Planning, and Learning** — Malik Ghallab, Dana Nau, Paolo Traverso (2024). Cambridge University Press pre-publication edition. *Primary text.*

2. **Artificial Intelligence: A Modern Approach (4th Edition)** — Stuart Russell, Peter Norvig (2021). Pearson. *Accessible undergraduate supplement.*

3. **Reinforcement Learning: An Introduction (2nd Edition)** — Richard S. Sutton, Andrew G. Barto (2018; free PDF revision 2020). MIT Press. *Primary reference for Module 3 RL coverage.*

4. **Planning Algorithms** — Steven M. LaValle (2006). Cambridge University Press; freely available author edition. *Primary reference for Module 8 motion planning.*

5. **Behavior Trees in Robotics and AI: An Introduction** — Michele Colledanchise, Petter Ögren (September 2017; revised 2018 as a CRC Press book). arXiv:1709.00084. *Primary reference for Modules 4A and 4B.*

6. **PDDLStream: Integrating Symbolic Planners and Blackbox Samplers via Optimistic Adaptive Planning** — Caelan Reed Garrett, Tomás Lozano-Pérez, Leslie Pack Kaelbling (2020). Proceedings of ICAPS 2020 (arXiv:1802.08705, 2018). *TAMP reference for Module 8.*

7. **Describe, Explain, Plan and Select: Interactive Planning with Large Language Models Enables Open-World Multi-Task Agents** — Zihao Wang, Shaofei Cai, Guanzhou Chen, Anji Liu, Xiaojian Ma, Yitao Liang (NeurIPS 2023; arXiv:2302.01560). *Representative LLM+planning method paper for Module 9.*

---

### Additional references cited in the course but not in the local PDF library

The following references are cited in module text but the corresponding PDFs are not in `references/` (either because they are paywalled or were not downloaded). Recommend acquiring these separately if you go deep on the cited topic:

- **Markov Decision Processes: Discrete Stochastic Dynamic Programming** — Martin L. Puterman (1994). Wiley. Rigorous MDP theory; relevant for Module 3 proofs. (Paywalled.)
- **Hart, Nilsson & Raphael** — *A formal basis for the heuristic determination of minimum cost paths* (1968). IEEE Transactions on Systems Science and Cybernetics 4(2). Original A* paper; Module 1.
- **Helmert** — *The Fast Downward Planning System* (2006). JAIR 26. Production classical planner reference; Module 1.
- **Hoffmann & Nebel** — *The FF Planning System* (2001). JAIR 14. Origin of hFF heuristic; Module 1.
- **Bonet & Geffner** — *Planning as Heuristic Search* (2001). Artificial Intelligence 129. h_max and h_add heuristics; Module 1.
- **Cresswell, McCluskey & West** — *Acquiring Planning Domain Models Using LOCM* (2013). Knowledge Engineering Review 28(2). Action-model learning; Module 1.
- **Erol, Hendler & Nau** — *Semantics for Hierarchical Task-Network Planning* (1994). Foundational HTN paper; Module 2.
- **Nau et al.** — *SHOP2: An HTN Planning System* (2003). JAIR 20. Module 2.
- **Patra, Mason, Bercher, Ghallab, Nau & Traverso** — *UPOM: Learning to Act Using UCT and Operational Models* (2020). ICAPS. Module 6.
- **Morris, Muscettola & Vidal** — *Dynamic Control of Plans with Temporal Uncertainty* (2001). IJCAI. STNU dynamic controllability; Module 7.
- **Cimatti, Pistore, Roveri & Traverso** — *Weak, Strong, and Strong Cyclic Planning via Symbolic Model Checking* (2003). Artificial Intelligence 147. Module 5.
- **Karaman & Frazzoli** — *Sampling-based Algorithms for Optimal Motion Planning* (2011). IJRR 30. RRT* paper; Module 8.
- **Kavraki, Švestka, Latombe & Overmars** — *Probabilistic Roadmaps for Path Planning in High-Dimensional Configuration Spaces* (1996). IEEE TRA 12. PRM paper; Module 8.
- **Mnih et al.** — *Human-level Control Through Deep Reinforcement Learning* (2015). Nature 518. The DQN paper; Module 3.
- **Schulman, Wolski, Dhariwal, Radford & Klimov** — *Proximal Policy Optimization Algorithms* (2017). arXiv:1707.06347. Module 3.
- **Rintanen** — *Madagascar: Scalable Planning with SAT* (2014). Or Rintanen's survey chapter in the *Handbook of Knowledge Representation* (Elsevier, 2008). SAT-based classical planning; Modules 1–2.
