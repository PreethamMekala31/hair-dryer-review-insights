# AI Product Intelligence Agent | RAG & Customer Review Analytics

![Project thumbnail](assets/thumbnail.png)

**[Try the live demo](https://hair-dryer-review-agent.streamlit.app)**

Ask a product question in plain English. The agent queries a database of 11,112 Amazon hair dryer reviews, retrieves and reads the relevant ones, and answers with citations. Code and a second model then check its answer.

## Results

| Test | Result |
|---|---|
| Held-out questions, run once at the end | **43 of 43 passed** (95% interval 92% to 100%) |
| Held-out answers with an unsupported citation, judged by a second model | 0 of 18 |
| Average per question | $0.023, 9 seconds |
| Complaint tagging, F1 against 50 human-labelled reviews | **LLM 0.91**, keyword rules 0.69 |

Run in December 2026 with Claude Sonnet 5.6 as the agent and Claude Haiku 5.5 as the citation checker. Full results: [`eval/agent_results_final.md`](eval/agent_results_final.md).

A later check of every cited review found one misleading citation that the second model missed: a reviewer's older dryer was counted as the one under review.

Built with Claude as a coding assistant.

**What this does and does not show.** The questions cover one dataset and were written with the same AI assistant that helped build the agent, so they show that it handles the kinds of question it was designed for. A perfect score also means the test cannot show where the agent breaks. Harder questions written by someone else are the next step. The complaint tagging scores rest on 50 reviews labelled by one person.

### How the test improved

1. The agent passed all 9 of the first practice questions, but a manual read found it citing a review for "smoke" that only mentioned sparks and melting. The test was too easy to notice.
2. I added 20 harder questions and a second model that checks each citation against the full review.
3. The agent then passed 14 of 15 practice questions. The one failure was the grader's: all nine citations were accurate, but its word list was too narrow. That was fixed.
4. The citation checker flagged a correct date because it was never shown review dates. That was fixed too, before the held-out run.

## The agent

```
question -> pick a tool -> run it -> read the result -> repeat -> answer -> checks -> user
```

| Tool | What it does | Safeguard |
|---|---|---|
| `run_sql` | Counts, averages, rankings | Read-only, two tables only, 5 second and 50 row limits |
| `search_reviews` | Retrieves reviews by full-text search (BM25) | At most 15 reviews a call |
| `check_verified` | Compares complaint rates for verified and unverified reviews | Fixed calculation, not left to the model |
| `flag_for_human` | Queues dangerous reviews for a person | Only accepts real review ids |

**Checks on every answer:** each cited review must have been retrieved in that run, and each number should appear in a tool result. A small, cheap model then compares each cited review with the claim made about it. If a check fails, the answer goes back once to be fixed. Anything still wrong is shown to the user as a warning.

**Why the citation check exists:** in an early run every figure was right, but the agent cited one review for "sparks and smoke" when it mentioned sparks and melting, not smoke. Checking that a review was retrieved is not the same as checking that it supports the claim.

**Evaluation:** 58 questions with known answers, 15 for development and 43 held out.

| Level | Covers |
|---|---|
| Basic (38) | Figures, trust checks, evidence, triage, questions the data cannot answer |
| Hard (20) | Wording that differs from the reviews, false assumptions, several steps, tempting but unanswerable questions |

Code decides pass or fail. Citation support is reported separately because a model judges it, and that model is tested on 16 hand-written claims with known answers (`src/citations.py`).

**Design choices to know about**
- Retrieval matches words, not meaning. The agent makes up for this by writing its own synonyms: asked about "physical discomfort to hold", it searched for wrist, arm, ache, arthritis and carpal tunnel. No practice question has failed because of retrieval, so embeddings were not added. None of the held-out questions did either.
- Complaint tags come from the keyword baseline, so tag counts carry its errors.
- The number check catches invented figures. It does not prove a real figure was used correctly.

## Review analysis

Start with [`reports/memo.md`](reports/memo.md) and `reports/dashboard.html` (download it and open it in a browser).

### Main findings

- Breaking or stopping work is the most common complaint, in about 31% of 1 to 3 star reviews.
- When customers say how long the dryer lasted, two in three failures came in under 12 months.
- One product had far more reviews mentioning smoke, sparks or burns (21% against 2.3%). 89% of those mentions were in unverified reviews, and the gap shrinks to 4.1% against 1.8% among verified purchases.

These come from the keyword baseline and are shares of reviews, not failure rates.

### Pipeline

| Step | File | What it does |
|---|---|---|
| Clean | `src/clean.py` | Downloads and checks the raw file, undoes HTML, drops 357 reviews of products that are not hair dryers, loads SQLite |
| Baseline | `src/tag_rules.py` | Tags complaints with keyword rules |
| LLM | `src/tag_llm.py` | Tags with Claude, using a fixed list of tags, a cache and error handling |
| Index | `src/tools.py` | Builds the search index the agent uses |
| Label | `src/make_labeler.py` | Builds a page for labelling the 200 held-out reviews by hand |
| Evaluate | `src/evaluate.py` | Precision, recall and F1 for each tagger |
| Report | `src/analyze.py`, `sql/analysis.sql` | SQL analysis, dashboard, memo and CSVs for Tableau or Power BI |

## Run it

```
pip install -r requirements.txt
python run.py          # downloads the data and builds everything that needs no AI
python -m pytest
```

The AI parts need a key from the Claude Console. Calls cost money, so set a spending limit there first.

```
export ANTHROPIC_API_KEY=your-key        # Windows PowerShell: $env:ANTHROPIC_API_KEY="your-key"
python src/agent.py "Which dryer gets the most safety complaints?"
streamlit run app.py                     # the demo app
python src/eval_agent.py --dev           # 15 development questions: improve the prompt with these
python src/eval_agent.py                 # 43 held-out questions: run at the end
python src/citations.py                  # test the citation checker itself
```

The LLM tagger is separate:

```
python src/tag_llm.py                    # 200 held-out reviews
python src/evaluate.py
python src/tag_llm.py --all              # all 2,572 low-star reviews
python src/analyze.py --source llm       # rebuild the dashboard and memo from LLM tags
```

**Put the demo online:** push the project to GitHub, create an app on Streamlit Community Cloud that points to `app.py`, and add `ANTHROPIC_API_KEY` under the app's secrets. Never commit the key. Visitors spend your credit: the app allows 5 questions per visit, but a page refresh resets that, so the spending limit is what protects you.

## How good are the tags?

I labelled 50 reviews by hand before seeing any tagger's answers, then scored both taggers against my labels.

| Tagger | Precision | Recall | F1 (95% interval) | All tags right |
|---|---|---|---|---|
| Keyword rules | 0.80 | 0.60 | 0.69 (0.60 to 0.76) | 42% of reviews |
| Claude Haiku 5.5 | 0.89 | 0.94 | **0.91 (0.87 to 0.96)** | 78% of reviews |

- **The rules miss about 4 in 10 complaints.** They have no pattern for lines like "So hot I couldn't use it except to thaw ice in my freezer."
- **The LLM's gain is mostly recall.** On safety and size complaints the rules did about as well, though those rest on only 7 and 5 reviews.
- **A fresh sample mattered.** On reviews read before the rules were written, the rules scored 0.77 against Claude's tags. That flattered them.

Full results by tag: [`eval/tagger_results_final.md`](eval/tagger_results_final.md).

**What still uses the keyword rules:** the dashboard, the memo and the agent's complaint counts. The agent was tested with those tags, so switching it to LLM tags means testing it again. That is the planned next version. Expect counts to rise, because the rules miss complaints.

**How the reviews were split:** 241 reviews were read while the rules were being written (`eval/dev_ids.csv`). The 50 scored here are the first of 200 drawn at random from the rest. To add labels, open `eval/label_reviews.html` after running `python run.py`, save the download as `eval/human_labels.csv` and run `python src/evaluate.py`, which refuses reviews from the first group.

## Limits

- Reviewers are not a random sample of buyers, and the reviews end in 2015.
- A safety mention is a customer's account, not a confirmed defect.
- Time to failure is read from text with patterns. It is missing for most failure reviews.

## Data

Amazon customer reviews of hair dryers, released for the 2020 Mathematical Contest in Modeling (Problem C). The script downloads a public copy and checks its hash. The raw data is not in this repository, and customer IDs are dropped during cleaning.
