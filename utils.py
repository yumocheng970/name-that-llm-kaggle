"""Shared code for the Name That LLM project.

Notebooks import everything with `from utils import *`.
Only final, reusable functions and decisions live here.
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             f1_score, make_scorer, matthews_corrcoef,
                             precision_score, recall_score)
from sklearn.model_selection import (GroupKFold, GroupShuffleSplit,
                                     cross_validate)
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

# ---------------------------------------------------------------------
# Shared settings
# ---------------------------------------------------------------------
DATA_DIR = "/content/drive/MyDrive/CS6140/name-that-llm-data/"
TEXT_COL = "text"
LABEL_COL = "model"
GROUP_COL = "prompt_id"
RANDOM_STATE = 42
N_SPLITS = 5


def load_data():
    """Load the raw train and test CSV files from Drive."""
    train = pd.read_csv(DATA_DIR + "train.csv")
    test = pd.read_csv(DATA_DIR + "test.csv")
    return train, test


# ---------------------------------------------------------------------
# Decisions from 01_data.ipynb
# ---------------------------------------------------------------------
# Sentence end: . ! ? optionally followed by closing quotes or brackets
SENT_END = r"[.!?]+[\"”’')\]]*(?=\s|$)"

# Rare punctuation features removed after filter and wrapper selection
STYLE_DROP = ["exclaim_rate", "paren_rate", "question_rate"]

# The 12 style features kept for training
STYLE_KEEP = [
    "word_count", "sentence_count", "avg_word_len", "log_avg_sentence_len",
    "em_dash_rate", "semicolon_rate", "comma_rate", "colon_rate",
    "quote_rate", "curly_apos_rate", "has_em_dash", "has_semicolon",
]


# ---------------------------------------------------------------------
# Style features
# ---------------------------------------------------------------------
def style_features(texts):
    """Compute all 15 handcrafted style features (fixed formulas, no fitting)."""
    # Missing or empty texts become "" so nothing divides by zero
    s = pd.Series(list(texts)).fillna("").astype(str)
    words = s.str.split()
    wc_raw = words.str.len()
    wc = wc_raw.clip(lower=1)  # only changes texts with 0 words
    sc = s.str.count(SENT_END).clip(lower=1)
    out = pd.DataFrame({
        "word_count": wc_raw,
        "sentence_count": sc,
        "avg_word_len": words.apply(lambda w: np.mean([len(x) for x in w]) if w else 0.0),
        "log_avg_sentence_len": np.log1p(wc / sc),
        "em_dash_rate": s.str.count("—") / wc,
        "semicolon_rate": s.str.count(";") / wc,
        "comma_rate": s.str.count(",") / wc,
        "colon_rate": s.str.count(":") / wc,
        "question_rate": s.str.count(r"\?") / wc,
        "exclaim_rate": s.str.count("!") / wc,
        "paren_rate": s.str.count(r"\(") / wc,
        "quote_rate": s.str.count("[“”\"]") / wc,
        "curly_apos_rate": s.str.count("’") / wc,
        "has_em_dash": s.str.contains("—").astype(int),
        "has_semicolon": s.str.contains(";").astype(int),
    })
    return out


def style_features_kept(texts):
    """Only the 12 selected style features."""
    return style_features(texts)[STYLE_KEEP]


# ---------------------------------------------------------------------
# Feature builders (all return UNFITTED transformers)
# ---------------------------------------------------------------------
def make_word_tfidf():
    return TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)


def make_char_tfidf():
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2,
                           sublinear_tf=True, lowercase=False)


def make_style():
    return make_pipeline(FunctionTransformer(style_features_kept), StandardScaler())


def make_features():
    """Word TF-IDF + char TF-IDF + 12 scaled style features. Unfitted."""
    return FeatureUnion([
        ("word", make_word_tfidf()),
        ("char", make_char_tfidf()),
        ("style", make_style()),
    ])

def make_nb_features():
    """Word + char TF-IDF only, no style features. Unfitted.

    For Naive Bayes, which needs non-negative input (the scaled style
    features can be negative).
    """
    return FeatureUnion([
        ("word", make_word_tfidf()),
        ("char", make_char_tfidf()),
    ])

# ---------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------
def evaluate(model, texts, labels, groups, return_train=False):
    """5-fold GroupKFold (by prompt). Returns mean scores across folds.

    return_train=True also adds train_<metric> keys (for overfitting checks).
    Slower, so off by default.
    """
    scoring = {
        "balanced_accuracy": "balanced_accuracy",
        "macro_precision": "precision_macro",
        "macro_recall": "recall_macro",
        "macro_f1": "f1_macro",
        "accuracy": "accuracy",
        "mcc": make_scorer(matthews_corrcoef),
    }
    res = cross_validate(model, texts, labels, groups=groups,
                         cv=GroupKFold(n_splits=N_SPLITS), scoring=scoring,
                         return_train_score=return_train, n_jobs=-1)
    out = {name: res[f"test_{name}"].mean() for name in scoring}
    if return_train:
        out.update({f"train_{name}": res[f"train_{name}"].mean()
                    for name in scoring})
    return out

def score_predictions(y_true, y_pred):
    """The same 6 metrics as evaluate(), for one set of predictions
    (e.g. a holdout split)."""
    return {
        "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
        "macro_precision": precision_score(y_true, y_pred, average="macro",
                                           zero_division=0),
        "macro_recall": recall_score(y_true, y_pred, average="macro",
                                     zero_division=0),
        "macro_f1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "accuracy": accuracy_score(y_true, y_pred),
        "mcc": matthews_corrcoef(y_true, y_pred),
    }
  
def group_train_test_split(df, test_size=0.2):
    """Fixed train/test split by prompt (no prompt appears on both sides).
    test_size is a share of PROMPTS, not rows."""
    gss = GroupShuffleSplit(n_splits=1, test_size=test_size,
                            random_state=RANDOM_STATE)
    tr_idx, te_idx = next(gss.split(df, groups=df[GROUP_COL]))
    return (df.iloc[tr_idx].reset_index(drop=True),
            df.iloc[te_idx].reset_index(drop=True))
