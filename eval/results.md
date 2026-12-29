# Tagger agreement (no human labels yet)

There is no `eval/human_labels.csv`, so nothing here measures accuracy. The table shows how closely the keyword rules agree with Claude's tags on the development sample, which was read before the rules were written, so it flatters them.

## Keyword rules

200 reviews. Precision 0.78, recall 0.76, F1 0.77 (95% interval 0.74 to 0.81). All tags right on 55% of reviews.

| Tag | Reviews with tag | Precision | Recall | F1 |
|---|---|---|---|---|
| failure | 74 | 0.85 | 0.82 | 0.84 |
| safety | 18 | 0.84 | 0.89 | 0.86 |
| weak | 45 | 0.86 | 0.67 | 0.75 |
| too_hot | 16 | 0.75 | 0.75 | 0.75 |
| noise | 16 | 0.76 | 1.00 | 0.86 |
| size_weight | 23 | 0.81 | 0.91 | 0.86 |
| design | 52 | 0.70 | 0.63 | 0.67 |
| hair_result | 11 | 0.62 | 0.73 | 0.67 |
| service_listing | 27 | 0.72 | 0.67 | 0.69 |
