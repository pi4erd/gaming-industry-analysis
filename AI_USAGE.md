# AI Usage

This project uses AI as a support tool for routine technical tasks, not as an
autonomous decision-maker.

## Use table

| Date | Tool | What I asked | What I used | Where in the project | How I verified it |
|---|---|---|---|---|---|
| 2026-11-03 | Copilot | "Document how the metadata is structured and add the change to the changelog." | Documentation drafting and repo-change tracking. | `datasets/raw/README.md`, `CHANGELOG.md` | Reviewed for consistency with the actual loader output before and after manual changes. |
| 2026-11-06 | Copilot | "Add these listed risks to the risk register." | Wording and document generation. | `paperwork/risk_register.md` | Reviewed whether whatever AI generated makes sense in the context of the project. |
| 2026-11-08 | Copilot | "Extract and properly format decision information from project_charter.txt" | Paperwork and wording | `docs/project_charter.txt`, `data/decision_charter.md` | Read through the charter and modified manually until getting the desired result. |
| 2026-12-17 | Copilot | "Extract the code from 02_classification_and_counts.ipynb into classification.py | Glorified copy-paste | `notebooks/02_classification_and_counts.ipynb`, `src/classification.py` | Checked and validated the code manually |

## Main uses
- Summarizing project documentation and improving clarity.
- Helping review dataset/source setup and repository structure.
- Assisting with write-ups for project notes, changelogs, and documentation.

## Not used for
- Project decisions, including research questions, scope choices, and final direction.
- Final judgment on methods, conclusions, or analysis outcomes.
- Autonomous execution of work without human review and approval.
- Code generation.

## Review and approval
- Every change made with AI assistance is reviewed by a person before being accepted.
- No task is assigned to the agent without explicit permission from the project owner.
