# AI Usage

This project uses AI as a support tool for routine technical tasks, not as an autonomous decision-maker.

## Use table

| Date | Tool | What I asked | What I used | Where in the project | How I verified it |
|---|---|---|---|---|---|
| 2026-11-03 | AI coding assistant | “Tighten the project charter and make it more concise and assignment-appropriate.” | Decision framing and charter wording. | `paperwork/project_charter.txt` | Reviewed and modified to fit my idea of the project. |
| 2026-11-03 | AI coding assistant | “Make `src/load.py` generate reproducibility metadata for each dataset: rows, columns, types, missingness, duplicates, period coverage, and retrieval dates.” | Debugging and code generation for `src/load.py`, including metadata schema design and loader changes. | `src/load.py` (`_profile_dataset`, `_save_metadata`, `main`); `datasets/raw/README.md`; `CHANGELOG.md` | Reviewed the generated code line-by-line. Commit fbfc882474aa5eff501f1fadd0a3b60b3f192821 is the result of this review. |
| 2026-11-03 | AI coding assistant | “Document how the metadata sidecar is structured and add the change to the changelog.” | Documentation drafting and repo-change tracking for reproducibility metadata. | `datasets/raw/README.md`; `CHANGELOG.md` | Reviewed for consistency with the actual loader output before and after manual changes. |
| 2026-11-03 | AI coding assistant | “Make the sidecar explanation use bullet points and separate exceptional notes.” | Documentation reformatting for clarity and structure. | `datasets/raw/README.md` | Same as previous. |

## Notes

### Main uses
- Drafting and refining code, scripts, and configuration snippets.
- Explaining errors, debugging issues, and suggesting likely fixes.
- Summarizing project documentation and improving clarity.
- Helping review dataset/source setup and repository structure.
- Assisting with concise write-ups for project notes, changelogs, and documentation.

### Not used for
- Project decisions, including research questions, scope choices, and final direction.
- Final judgment on methods, conclusions, or analysis outcomes.
- Autonomous execution of work without human review and approval.

### Review and approval
- Every change made with AI assistance is reviewed by a person before being accepted.
- No task is assigned to the agent without explicit permission from the project owner.
