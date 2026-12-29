"""Write the agent's answers from an evaluation run to a readable file: python src/show_answers.py"""
import json

from config import EVAL


def main():
    runs = json.loads((EVAL / "agent_runs_test.json").read_text())
    parts = [f"## {r['id']}. {r['question']}\n\n{r['answer']}\n\n"
             f"*{'Passed' if r['passed'] else 'Failed: ' + r['reason']}. Tools: "
             f"{', '.join(s['tool'] for s in r['steps']) or 'none'}. ${r['cost']:.3f}*\n" for r in runs]
    (EVAL / "agent_answers_final.md").write_text("# Answers to the held-out questions\n\n" + "\n".join(parts), encoding="utf-8")
    print(f"Wrote {len(runs)} answers to eval/agent_answers_final.md")


if __name__ == "__main__":
    main()
