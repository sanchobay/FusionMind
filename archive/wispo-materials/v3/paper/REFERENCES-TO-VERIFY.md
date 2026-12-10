# References of the paper: what was checked and what a person must confirm

For the team, before the paper is submitted. Written 8 December 2026 by an AI agent (helper `paper-2`).

The paper (`FusionMind-paper.md`, `.pdf`) cites 15 works. Twelve carry the mark † in the reference list: they were
located and checked on the web by an AI agent on 2026-12-08 (`references-verified.md` in this folder, written by
another AI helper). That check covers the bibliographic record only (title, authors, venue, year, volume, pages,
identifier), read from the page named below. It is not a human check. The repository's rule is that a source proposed
by an AI stays "unverified" until a person checks it (`AGENTS.md`, rule 7, lines 43 to 44 on `origin/main`).

**Status of every † row: checked on the web by an AI agent on 2026-12-08; a human must confirm before submission.**

What a person does for each † row: open the DOI or URL; confirm the record as printed in the paper; read the part
of the work that supports the paper's sentence (column "Used for") and confirm that the sentence says no more than
the work does. If a work cannot be confirmed, delete its sentence (each was written so that it can be removed alone)
and renumber the list.

## Marked † (12)

| No. | Full citation as printed | DOI or URL | Page opened by the AI check | Used for (the paper's sentence) | Register entry |
|---|---|---|---|---|---|
| 1 | J. G. Ziegler, N. B. Nichols (1942). Optimum Settings for Automatic Controllers. Transactions of the ASME 64(8), 759-765. | DOI 10.1115/1.4019264 | Crossref search by title, then https://api.crossref.org/works/10.1115/1.4019264 (record only, no abstract) | Section 2: rules for choosing PID settings go back to Ziegler and Nichols. | none |
| 3 | Reuven Rubinstein (1999). The Cross-Entropy Method for Combinatorial and Continuous Optimization. Methodology and Computing in Applied Probability 1(2), 127-190. | DOI 10.1023/A:1010091220143 | https://link.springer.com/article/10.1023/A:1010091220143 (abstract read); Crossref record | Section 2: Rubinstein presented the method for combinatorial and continuous problems. | C-06, unverified (its two claims are pending) |
| 5 | Mario Lucic, Karol Kurach, Marcin Michalski, Sylvain Gelly, Olivier Bousquet (2018). Are GANs Created Equal? A Large-Scale Study. Advances in Neural Information Processing Systems 31 (NeurIPS 2018). arXiv:1711.10337. | arXiv:1711.10337 | https://papers.nips.cc/paper/2018/hash/e46de7e1bcaaced9a54f1e9d0d2f800d-Abstract.html and https://arxiv.org/abs/1711.10337 | Section 2: a reported gain can come from a larger computational budget rather than from the method. | none. Page numbers not confirmed (the proceedings page does not show them); the paper prints none. |
| 6 | Prabhu Teja Sivaprasad, Florian Mai, Thijs Vogels, Martin Jaggi, François Fleuret (2020). Optimizer Benchmarking Needs to Account for Hyperparameter Tuning. Proceedings of the 37th International Conference on Machine Learning, PMLR 119:9036-9045. arXiv:1910.11758. | arXiv:1910.11758 | https://proceedings.mlr.press/v119/sivaprasad20a.html and https://arxiv.org/abs/1910.11758 | Section 2: a comparison should count the cost of tuning each method's settings. | none |
| 7 | Dami Choi, Christopher J. Shallue, Zachary Nado, Jaehoon Lee, Chris J. Maddison, George E. Dahl (2019). On Empirical Comparisons of Optimizers for Deep Learning. arXiv preprint arXiv:1910.05446. | arXiv:1910.05446 | https://arxiv.org/abs/1910.05446 | Section 2: the tuning protocol, above all the search space, can be the most important factor in which method ranks higher. The paper says it is a preprint. | none |
| 8 | Joseph P. Simmons, Leif D. Nelson, Uri Simonsohn (2011). False-Positive Psychology: Undisclosed Flexibility in Data Collection and Analysis Allows Presenting Anything as Significant. Psychological Science 22(11), 1359-1366. | DOI 10.1177/0956797611417632 | https://api.crossref.org/works/10.1177/0956797611417632; Europe PMC record (abstract) | Section 2: freedom in how data are collected, analysed and reported raises the rate of false-positive findings. | none |
| 9 | Brian A. Nosek, Charles R. Ebersole, Alexander C. DeHaven, David T. Mellor (2018). The preregistration revolution. Proceedings of the National Academy of Sciences 115(11), 2600-2606. | DOI 10.1073/pnas.1708274114 | https://api.crossref.org/works/10.1073/pnas.1708274114; Europe PMC record (abstract) | Section 2: fixing the questions and the analysis plan before seeing the outcomes keeps the test of a prediction apart from an explanation made afterwards. | none |
| 10 | Gavin C. Cawley, Nicola L. C. Talbot (2010). On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. Journal of Machine Learning Research 11(70), 2079-2107. | https://jmlr.org/papers/v11/cawley10a.html (no DOI on the page) | https://jmlr.org/papers/v11/cawley10a.html | Section 2: over-fitting while settings are chosen biases the performance estimate, and the bias can be as large as the differences between the methods compared. | none |
| 11 | B. Efron (1979). Bootstrap Methods: Another Look at the Jackknife. The Annals of Statistics 7(1), 1-26. | DOI 10.1214/aos/1176344552 | https://api.crossref.org/works/10.1214/aos/1176344552 (record only) | Section 2: the bootstrap as a method for assessing the accuracy of an estimate (with [12]). | none |
| 13 | Bobak Shahriari, Kevin Swersky, Ziyu Wang, Ryan P. Adams, Nando de Freitas (2016). Taking the Human Out of the Loop: A Review of Bayesian Optimization. Proceedings of the IEEE 104(1), 148-175. | DOI 10.1109/JPROC.2015.2494218 | https://api.crossref.org/works/10.1109/JPROC.2015.2494218 (record only) | Section 2: Bayesian optimization, used only in the exploratory Section 7, is reviewed there. | none |
| 14 | Carl Edward Rasmussen, Christopher K. I. Williams (2006). Gaussian Processes for Machine Learning. The MIT Press. ISBN 0-262-18253-X. | DOI 10.7551/mitpress/3206.001.0001 | https://gaussianprocess.org/gpml/ (the book's own site); Crossref record | Section 2: Gaussian-process models are treated in this textbook. | none |
| 15 | National Institute of Standards and Technology (2015). Secure Hash Standard (SHS). Federal Information Processing Standards (FIPS) 180-4, August 2015. | DOI 10.6028/NIST.FIPS.180-4 | https://csrc.nist.gov/pubs/fips/180-4/upd1/final; https://csrc.nist.gov/projects/hash-functions; Crossref record (the PDF could not be read as text) | Section 3.7: SHA-256 is the fingerprint of each result file; a fingerprint reveals that a file changed. | none |

## Not marked (3): verified by the science owner, as the brief says

| No. | Full citation as printed | DOI | Status on record | What a person must still confirm |
|---|---|---|---|---|
| 2 | Daniel E. Rivera, Manfred Morari, Sigurd Skogestad (1986). Internal Model Control. 4. PID Controller Design. Industrial & Engineering Chemistry Process Design and Development 25(1), 252-265. | DOI 10.1021/i200032a041 | Register C-05: "verified" by Sanzhar Kuralbay on 2026-11-25 (`docs/citations.toml` lines 116 to 118). | Nothing for the record. The series number "4." in the title comes from the register's note; Crossref omits it. |
| 4 | Pieter-Tjerk de Boer, Dirk P. Kroese, Shie Mannor, Reuven Y. Rubinstein (2005). A Tutorial on the Cross-Entropy Method. Annals of Operations Research 134(1), 19-67. | DOI 10.1007/s10479-005-5724-z | Register C-18: "verified" by Sanzhar Kuralbay on 2026-11-25 (lines 379 to 381). | Nothing for the record. Section 2 and 3.4 paraphrase it (local minimum; convergence results only in the limit; the general scheme): the register's claims C-18.1 to C-18.6 hold the page-level details. |
| 12 | Bradley Efron, Robert Tibshirani (1985). The Bootstrap Method for Assessing Statistical Accuracy. Behaviormetrika 12(17), 1-35. | DOI 10.2333/bhmk.12.17_1 | Register C-20 still says "unverified" (line 462). The science owner's check is recorded only in the package (`05-G2-team-only/Recovered-approval-and-C20-attestation.txt`, lines 53 and 62: "Team adoption has not been recorded"). | That the team adopts the check, or the register is updated by a person. The paper cites it for the general method only, as the AI check advises (its three specific claims C-20.1 to C-20.3 are unchecked). If the team does not adopt it, mark it † or delete it. |

## Other points for the person who checks

1. **Register rule.** `AGENTS.md` (lines 43 to 44, status "proposed") says to cite only IDs in `docs/citations.toml`. Eleven of
   the 15 references are not in the register (1, 5 to 11, 13, 14, 15). The brief for the paper chose the † mark
   instead. The science owner decides: add them to the register, or accept the † approach for the paper.
2. **Cut on 8 December, can be restored by a person.** The sentence "Control of fusion plasmas is an active research
   area" with Degrave et al. (2022), Nature 602(7897), 414-419, DOI 10.1038/s41586-021-04301-9 (register C-01,
   "unverified"). The project allows that sentence only with a verified citation (`docs/TRD.md` line 398). Restore it
   only after a person verifies C-01.
3. **Dropped earlier by the first paper helper**, not cited now: Skogestad 2003, Agarwal et al. 2021, Jones et al. 1998,
   Seo et al. 2024, Bergstra and Bengio 2012.
4. **Not attributed on purpose.** Who introduced "expected improvement" (the AI check could not confirm the 1978
   source): the paper uses the term without a citation.
