# How much of Proposition 3 is new?

Editorial literature check for the [21-page paper, §6.3](https://github.com/thinksyncs/thanks_is_matter-public/blob/33a68e0fe41cb3b658a5741305e9d40a2bfab9ee/paper/alphaxiv.tex#L941-L1042) · 31 December 2026

The referees had the manuscript and its supporting files. This separate check consulted the sources below. It is a focused comparison, with no claim of priority.

## What follows from older results

A path has two labels. The first records the closings attributed to the speaker. The second records which closings the model receives. Under the paper's fixed script, either label specifies the entire intended record on its side. Make a bipartite graph with one vertex per label on each side and one edge per feasible path.

For one turn the edges are as follows. A check mark means that a declared choice realizes that pair.

| Attributed wording | Nothing delivered | English delivered | Japanese delivered |
| --- | --- | --- | --- |
| Blank | ✓ | | |
| English | ✓ | ✓ | |
| Japanese | ✓ | | ✓ |

A set of jointly referenced paths that covers every label is an **edge cover**. Each side has $3^n$ vertices. Any cover of that size is a perfect matching because every vertex must appear exactly once.

Order the labels on both sides by the number of nonblank positions, using the same tie order. Delivery can erase a closing. It can never introduce one or change its language. Equal counts force identical labels. The matrix is therefore lower triangular with a one in every diagonal position. The diagonal is the unique perfect matching by the classical criterion of Godsil [1, 2]. In this fixture each pair of labels determines a unique path. This last detail is needed to turn uniqueness of the matching into uniqueness of the path set. Allowing duplicate ways to realize a diagonal pair would break that inference.

The paper's counting argument proves the same fact directly. The [finite check](probe_references.py) verifies the triangular form and single realization of every edge for one through four turns. The general argument above applies for every positive number of turns.

## What still has to be specified

A matching tells the tester which cases can cover both sets. It does not say where to observe a declaration or what data to compare at every turn. For a local closing, the paper uses literal transmission to check attribution and omission to check backend delivery. The two comparisons preserve different records. The speaker's original choice must remain available independently of the component being checked, as the [destination control](probe_destination.py) illustrates.

The strategy of relating outputs under transformed inputs has a long history. Chen, Cheung and Yiu [3, §3.4] combine checking a solution with transformations of a linear system. Chen, Tse and Zhou [4, §§2.2–2.3, 2.7] extend correctness using metamorphic relations. Here the equalities are checked on the finite observations. There is no extrapolation to unexecuted conversations. Niu et al. [5, §3.2] combine combinatorial coverage with relations among tests. Their coverage concerns combinations of factors. Proposition 3 covers whole transcript and delivery sequences and still executes every path. Earlier work also targets faults that emerge only in particular orders of events [6]. The adjacent switch in Table 6 is a deliberately constructed instance.

For courtesy itself, the Gemini CLI proposal [7] already describes a local response and exclusion from later model context. The useful difference here is a per-turn choice that lets the same wording take either destination, plus an audit that can show which obligation failed.

## Suggested contribution statement

> We specify how a declared local closing changes the speaker's record while leaving the model's task history unchanged. For a fixed reply script we identify the unique minimum set of paths that directly covers both intended record spaces under joint checking. Two comparisons per remaining path extend those checks to all observed conversations. We show how errors in destination changes and in the placement of the recorder escape weaker tests.

This is an application of known mathematical and testing principles. The design motivation explains why preserving a person's decision matters even when a task score is unchanged. The equal-input constraint requires its own justification.

## Sources checked

1. C. D. Godsil (1985). [Inverses of trees](https://doi.org/10.1007/BF02579440). *Combinatorica* 5, 33–39. The attribution to Lemma 2.1 was checked through [2].
2. Sasmita Barik, Shaun M. Fallat and Debabrota Mondal (2026). [Minimizing the smallest positive eigenvalue over bipartite and bipartite bicyclic graphs with a unique perfect matching](https://doi.org/10.1016/j.laa.2026.03.023). *Linear Algebra and its Applications* 740, 103–138. Lemma 1 explicitly restates the triangular criterion.
3. T. Y. Chen, S. C. Cheung and S. M. Yiu (1998). [Metamorphic Testing: A New Approach for Generating Next Test Cases](https://cse.hkust.edu.hk/faculty/scc/publ/CS98-01-metamorphictesting.pdf). HKUST-CS98-01.
4. Tsong Yueh Chen, T. H. Tse and Zhi Quan Zhou (2011). [Semi-Proving: An Integrated Method for Program Proving, Testing, and Debugging](https://doi.org/10.1109/TSE.2010.23). *IEEE Transactions on Software Engineering* 37(1), 109–125.
5. Xintao Niu, Yanjie Sun, Huayao Wu, Gang Li, Changhai Nie, Yu Lei and Xiaoyin Wang (2022). [Enhance Combinatorial Testing with Metamorphic Relations](https://doi.org/10.1109/TSE.2021.3131548). *IEEE Transactions on Software Engineering* 48(12), 5007–5029.
6. D. Richard Kuhn, James M. Higdon, James F. Lawrence, Raghu N. Kacker and Yu Lei (2012). [Combinatorial Methods for Event Sequence Testing](https://doi.org/10.1109/ICST.2012.147). First International Workshop on Combinatorial Testing, 601–609.
7. Zim-Inn (2025). [Feature Request: Implement a 'Comfort' or 'Thanks' Command/Button to Acknowledge User Sentiment While Saving Tokens](https://github.com/google-gemini/gemini-cli/issues/10094). Gemini CLI issue 10094, 28 September.
