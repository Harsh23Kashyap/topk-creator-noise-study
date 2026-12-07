# Paper selection

Speed-first shortlist (2 candidates, 1 Dec instruction). Candidates came from the publication list at https://www.haifeng-xu.com/sigma/pub.html, filtered to learning in strategic settings and information design with a simulation on synthetic instances. No paper was named or offered by the professor.

## Candidate 1: How Bad is Top-K Recommendation under Competing Content Creators?

- Venue and year: ICML 2023 (oral, per the arXiv comment). arXiv 2302.01971v2.
- Authors: Fan Yao, Chuanhao Li, Denis Nekipelov, Hongning Wang, Haifeng Xu. Xu is last author, affiliation "Department of Computer Science, University of Chicago" in the arXiv source author block; the others are at the University of Virginia (CS and Economics). Authorship verified from the source.
- Open access: https://arxiv.org/abs/2302.01971 (arXiv non-exclusive distribution license 1.0).
- Code: none released. No repository link in the arXiv page, the LaTeX source or the lab publication page. Code license: not applicable. The mechanism is fully specified in the paper (closed-form welfare in Lemma 1, the CCE linear program and Exp3 in Appendix "The Detailed Experimental Setup"), so a fresh NumPy and SciPy implementation is possible with no third-party code.
- Data: Synthetic Dataset-1 and Dataset-2 are generated from a stated recipe (random cluster sizes), no license needed. The MovieLens-1m experiment is out of scope here.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass (arXiv PDF and source).
  - Artifact: pass by reimplementation from pip packages (numpy, scipy); no compile-from-source toolchain.
  - Data: pass (synthetic, public recipe).
  - Compute fit: pass. The exact PoA check for n up to 5 and k = n actions is a linear program with k^n variables (at most 3125) and kn constraints (at most 25), solved with scipy linprog in well under a second per instance; 10 instances per (n, K) cell over the 14 cells of one table is far below 15 minutes on a laptop CPU, estimated conservatively. Not a wall-clock timing study.
  - Scale: pass. The claim (empirical PoA under 1 + 1/c(beta, K), decreasing in K and beta) is stated at exactly this small scale in Tables 1 and 3.
  - Gate result: PASS.
- Substance scores: scientific value 22/30 (a tight PoA bound for a widely used recommendation rule), centrality 18/25 (Xu is senior author; the topic is in his past line, not his current agents focus), headroom 14/20 (the paper reports only worst cases over 10 instances, the user count m for Dataset-1 is unstated, and Open Question 1 asks about non-Gumbel noise, which a small experiment can probe), scale invariance 13/15 (the bound is instance-free), application and fit 7/10. Total 74/100.

## Candidate 2: Multi-Sender Persuasion: A Computational Perspective

- Venue and year: ICML 2024. arXiv 2402.04971v4.
- Authors: Safwan Hossain, Tonghan Wang, Tao Lin (equal contribution), Yiling Chen, David C. Parkes (Harvard University), Haifeng Xu (University of Chicago), per the arXiv source author block.
- Open access: https://arxiv.org/abs/2402.04971 (arXiv non-exclusive distribution license 1.0).
- Code: no repository for this paper found in the arXiv source; the source cites third-party RL code only. Data: synthetic.
- Feasibility gate: not completed. Candidate 1 passed first, and the speed-first rule takes the first passing paper. The method uses neural-network approximation of equilibria, which is a heavier fit for a CPU-only quick package than candidate 1.
- Substance scores: not scored (gate not completed).

## Chosen paper

Chosen paper: How Bad is Top-K Recommendation under Competing Content Creators? (Yao, Li, Nekipelov, Wang, Xu, ICML 2023, arXiv 2302.01971v2). It is the first candidate that passed the gate: the primary result (exact PoA over coarse correlated equilibria on Synthetic Dataset-1 against the bound 1 + 1/c(beta, K)) runs as a small SciPy linear program on synthetic instances, with no released code to license and no compile step.
