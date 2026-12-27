# Metrics · e1-v1

Rank finite scores descending, ties ascending by document, revision, page, offset, chunk and length. One list of at most six hits feeds strictly increasing integer cutoffs 1–6, default 1,3,6. Missing ranks and later occurrences of a group have grade zero and retain their positions. This tightens preliminary 5A.2 precision to prevent repeated credit.

G counts distinct positive gold groups. C(i) counts fresh positives through rank i. Precision is C(k)/k, recall C(k)/G, hit indicates any positive, reciprocal rank is inverse first positive rank or zero. AP sums C(i)/i at fresh positive ranks through k and divides by min(k,G). DCG sums (2^grade − 1)/log2(i+1) through k. Binary mode maps positive grades to 1. nDCG divides by DCG of the complete descending distinct gold pool truncated at k.

Macro fields average all answerable rows including failed and empty searches at zero. Macro reciprocal_rank and average_precision are MRR and MAP. Zero gold requires abstain or deny, with no ranking metrics. Empty macro means no answerable cases. Denial and abstention accuracy use separate cohort sizes, null if absent. Successful empties divide by all scheduled cases. Duplicate rate divides redundant valid group occurrences by all returned slots, null without slots. Invalid anchors count separately.
