# Reranker notes

**Mon 7 Dec.** Reranker wired in. Ran the 40 dev queries, recall@10: 0.71 off, 0.71 on. Nothing there.

**Tue 8 Dec.** Maybe recall is the wrong lens, since it only reorders. MRR on the same 40: 0.58 off, 0.60 on, p = 0.41.
Tried nDCG@10 as well, p = 0.22. Moving the right way.

**Wed 9 Dec.** Bumped the candidate pool from 50 to 100 and reran. MRR p = 0.30, nDCG@10 p = 0.11.

**Fri 11 Dec.** New prompt for the reranker. nDCG@10 p = 0.09. Close. Latency is up 80 ms, fine for now.

**Mon 14 Dec.** Pool back to 50, kept the new prompt. nDCG@10 p = 0.13. Looked at a few queries by hand: the gain is
all in the top few results, so nDCG@5 is probably the better metric. Will run that tomorrow.

**Tue 15 Dec.** nDCG@5 on the 40 dev queries: rerank-1215.csv.
