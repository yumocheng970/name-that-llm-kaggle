
# Workflow Guide

How we work on this project day to day. Read [SETUP.md](SETUP.md) first.

---

## 1. Where things live

| Place | What it holds | Shared? |
|---|---|---|
| **GitHub** (this repo) | Code: `utils.py` and our notebooks | Yes, both of us |
| **Google Drive** (each person's own) | Raw data + your working copy of your notebook | No, each person has their own copy |
| **Colab** | A temporary computer that runs the cells | No, resets every session |

Data path (same for both of us):
```
/content/drive/MyDrive/CS6140/name-that-llm-data/
```

---

## 2. The key idea: share code, not results

**Every notebook runs on its own.** It loads the raw data from Drive and gets shared code from `utils.py`.
No notebook needs another notebook to be run first.

Things move between notebooks in three ways:

| What | Example | How it moves |
|---|---|---|
| Raw data | `train.csv` | Each notebook loads it from Drive |
| Processing steps | cleaning, TF-IDF, style features | As **functions** in `utils.py` |
| Decisions and small results | selected features, best parameters | As **constants** in `utils.py` (e.g. `BEST_C = 1.0`), or a small JSON file in the repo |

Same code + same raw data = same result. So rerunning is fast and safe.

### Why we never pass a finished feature matrix
TF-IDF learns from the data. With GroupKFold, features must be rebuilt **inside every fold**,
using only that fold's training data. A feature matrix built once on all the data leaks
validation data into training. That's why `make_features()` returns an **unfitted** transformer.

---

## 3. Files and owners

| File | What's in it | Owner |
|---|---|---|
| `utils.py` | Shared functions and constants | Each person edits only their own parts |
| `notebooks/01_data.ipynb` | Data, EDA, features, feature selection (Q1–19) | to be decideed |
| `notebooks/02_models.ipynb` | 3 models, initial results (Q20–27) | to be decideed |
| `notebooks/03_tuning.ipynb` | Tuning, regularization (Q28–36) | to be decideed |
| `notebooks/04a_analysis.ipynb` | Analysis: FE impact, bias, ethics, challenges | to be decideed |
| `notebooks/04b_analysis.ipynb` | Analysis: ablation, errors, model comparison | to be decideed |
| `final_notebook.ipynb` | All parts merged (end of project) | to be decideed |

Owners are proposed. We confirm them together.

**Only edit the notebooks you own.** "Save a copy in GitHub" replaces the whole file,
so if two people edit the same notebook, one person's work is lost.

---

## 4. Notebook vs. `utils.py`

Most code stays in the notebook. Only reusable, final functions go into `utils.py`.

| Stays in the notebook | Goes into `utils.py` |
|---|---|
| Exploration (charts, stats, checks) | Final functions other notebooks need |
| Experiments and comparisons | Decisions as constants (selected features, best params) |
| Results (tables, plots, confusion matrices) | |
| Markdown answers to the rubric questions | |

The grader grades the notebook. `utils.py` is our toolbox.

**Flow:** write and test a function in your notebook → when it's final and someone else
needs it, copy it into `utils.py`.

---

## 5. A normal work session

1. Open **your own** notebook from Drive (your working copy).
2. Run the setup cell: mounts Drive, clones the newest code, imports `utils`.
3. Work. Colab autosaves to Drive; `Ctrl+S` saves immediately.
4. At a checkpoint, save to GitHub (see below).

### Saving to GitHub
- **File → Save a copy in GitHub** → tick **Include private repos** →
  repo `yumocheng970/name-that-llm-kaggle`, branch `main`, path `notebooks/<file>.ipynb`.
- Before saving: **Edit → Clear all outputs** if there are old errors you don't want to keep.
- Save at meaningful checkpoints (end of a session, a finished section), not after every small change.
- If the save fails: try another browser, or turn off browser extensions.

### Updating `utils.py`
- Edit it on GitHub (pencil icon) → commit.
- The other person gets it automatically when they run the setup cell in a **new** session.
- **Same session:** rerunning `git clone` fails ("already exists"). Run `!git pull`, then restart the runtime.

### Slow steps
For slow steps like big grid searches: **save the result, not the work.**
Put the best parameters into `utils.py` as constants so other notebooks don't tune again.

---

## 6. Conventions (so merging is easy)

- **Variable names:** `train`, `test` for the DataFrames. Use `TEXT_COL`, `LABEL_COL`,
  `GROUP_COL`, `RANDOM_STATE`, `N_SPLITS` from `utils.py`.
- **`# SETUP` marker:** the first line of every setup cell must be `# SETUP`.
  The merge script skips these cells.
- **Headers with question numbers:** e.g. `### Q5: Missing values`.
- **Each notebook runs top to bottom on its own.** Test it with
  **Runtime → Restart and run all** now and then.

---

## 7. Final merge (Dec 9–10)

1. **Freeze:** all parts done, `utils.py` final.
2. **Run the merge script** (in Colab, from the repo folder):

   ```python
   import nbformat

   parts = ["01_data", "02_models", "03_tuning", "04a_analysis", "04b_analysis"]
   final = nbformat.v4.new_notebook()
   final.cells.append(nbformat.v4.new_code_cell(open("utils.py").read()))

   for p in parts:
       nb = nbformat.read(f"notebooks/{p}.ipynb", as_version=4)
       final.cells += [c for c in nb.cells
                       if not c.source.startswith("# SETUP")]

   nbformat.write(final, "final_notebook.ipynb")
   ```

   It puts `utils.py` at the top, then every part in order, skipping `# SETUP` cells.
3. **Add at the top:** title, team, who did what, and one clean setup cell
   (imports + `DATA_DIR = "..."  # change to your data folder`). No token, no `git clone`.
4. **Runtime → Restart and run all.** Fix errors until it runs top to bottom.
5. **Check:** all 47 questions answered, Kaggle score reported, teamwork list included.
6. Submit the `.ipynb` **with outputs**.

---

## 8. Rules

- Edit only your own notebooks and your own parts of `utils.py`.
- Changing a shared function's **name, input, or output**? Tell the other person first.
- Never commit data files (`*.csv`, `*.parquet`) or tokens.
- The repo stays **private** until the competition ends (Jan 13, 2027) and grades are in.
