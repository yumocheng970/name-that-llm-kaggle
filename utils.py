RANDOM_STATE = 42
N_SPLITS = 5
TEXT_COL, LABEL_COL, GROUP_COL = "text", "model", "prompt_id"

def make_features():
    """
    Return an unfitted sklearn transformer: text -> numbers.
    """
    ...

def evaluate(model, texts, labels, groups):
    """
    Run GroupKFold. Return a dict with the 4 mean scores.
    """
    ...
