# How repeated context affects cost

Each tool result can appear in several later requests. Shortening a log early in a task can therefore save more than shortening the final response by the same number of tokens.

An agent run is $N \ge 1$ model calls. Call 1 sends the fixed prefix $P$ ($u$ cold cache-write share, $1 - u$ warm cache-read share). After each call $i \in \{1, \dots, N - 1\}$, the loop appends $\delta_i$ tokens (tool results, prior reply, and prior thinking when kept), written to cache on call $i + 1$ and read on calls $i + 2, \dots, N$ (the final call's output is never cached). In units of one fresh input token, $w_c$, $r_c$ and $w_o$ weight cache writes, cache reads and output respectively.

$$
C = \underbrace{P\left(w_c u + r_c(N - u)\right)}_{\text{prefix re-reads}} + \underbrace{\sum_{i=1}^{N-1} \delta_i\left(w_c + r_c(N - 1 - i)\right)}_{\text{context growth}} + \underbrace{w_o \sum_{k=1}^{N} (o_k + h_k)}_{\text{output + thinking}}
$$

$$
\mathbb{E}[C_{\text{task}}] = \frac{\mathbb{E}[C]}{p_{\text{success}}}
$$

Here $o_k$ is visible output and $h_k$ is thinking output. The second equation models independent retries until success. The README compares total cost across all attempts in the evaluation, including failures.

[Lean proofs and verification](../proofs/README.md) · [Body of science (29 proofs & subagent economics)](SCIENCE.md) · [Math-in-prompt ablation](../results/ablation_v13_math/RESULT.md) · [Clean-restart ablation](../results/ablation_clean_restart/RESULT.md)

## What the models spent

The first figure shows how spending without a skill breaks down. The correlation between calls and cost is descriptive. Harder tasks can require both more calls and more output.

<img alt="Empirical cost mechanics across 288 held-out SWE-Bench Pro runs: visible output is only 11% to 26% of the bill across all six models, and corr(calls, cost) ranges from 0.58 to 0.91" src="../assets/math-summary-dark.svg">

The next figure compares the three conditions within each model. A shorter bar means a cheaper average run. The baseline for each model is its own mean cost without a skill.

<img alt="Per-run cost decomposition (prefix, context growth, visible output, thinking) for No skill, Ponytail, and nonhuman on Claude Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, Gemini Helium XHigh, and GPT-6.3 Astra High" src="../assets/cost-anatomy-dark.svg">
