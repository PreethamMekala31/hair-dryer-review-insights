# Tagger accuracy on held-out reviews

Scored against human labels for 50 of 200 held-out reviews. None of them were used to write the keyword rules.

## Keyword rules

50 reviews. Precision 0.80, recall 0.60, F1 0.69 (95% interval 0.60 to 0.76). All tags right on 42% of reviews.

| Tag | Reviews with tag | Precision | Recall | F1 |
|---|---|---|---|---|
| failure | 16 | 0.73 | 0.69 | 0.71 |
| safety | 7 | 0.88 | 1.00 | 0.93 |
| weak | 9 | 0.67 | 0.44 | 0.53 |
| too_hot | 7 | 1.00 | 0.29 | 0.44 |
| noise | 8 | 0.71 | 0.62 | 0.67 |
| size_weight | 5 | 1.00 | 1.00 | 1.00 |
| design | 14 | 0.78 | 0.50 | 0.61 |
| hair_result | 6 | 1.00 | 0.33 | 0.50 |
| service_listing | 8 | 0.83 | 0.62 | 0.71 |

## LLM claude-haiku-5-5/v1

50 reviews. Precision 0.89, recall 0.94, F1 0.91 (95% interval 0.87 to 0.96). All tags right on 78% of reviews.

| Tag | Reviews with tag | Precision | Recall | F1 |
|---|---|---|---|---|
| failure | 16 | 0.94 | 1.00 | 0.97 |
| safety | 7 | 0.78 | 1.00 | 0.88 |
| weak | 9 | 0.89 | 0.89 | 0.89 |
| too_hot | 7 | 1.00 | 0.86 | 0.92 |
| noise | 8 | 0.88 | 0.88 | 0.88 |
| size_weight | 5 | 0.83 | 1.00 | 0.91 |
| design | 14 | 0.92 | 0.86 | 0.89 |
| hair_result | 6 | 0.86 | 1.00 | 0.92 |
| service_listing | 8 | 0.89 | 1.00 | 0.94 |
