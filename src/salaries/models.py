"""Feature sets, models and error metric (notebook "new", section "Model").

Three feature sets are compared:

- ``understat``: 14 Understat season statistics;
- ``sofifa``: 9 SoFIFA ratings;
- ``both``: the two lists together.

Each set is completed with one-hot columns for the Understat position, the
league and the season, as in the notebook.

Three models are compared: Random Forest (the model of the study), CatBoost and
linear regression. As in the original notebook, every model is fitted on all
5,149 player-seasons and the error (RMSE, euros per week) is measured on the
same rows: it is a training error, not an error on unseen players.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

TARGET = "Wage"

UNDERSTAT_FEATURES = [
    "games", "time", "goals", "xG", "assists", "xA",
    "shots", "key_passes", "yellow_cards", "red_cards",
    "npg", "npxG", "xGChain", "xGBuildup",
]

SOFIFA_FEATURES = [
    "Reactions", "Finishing", "StandingTackle",
    "BallControl", "SlidingTackle", "Interceptions", "HeadingAccuracy",
    "LongPassing", "Vision",
]

FEATURE_SETS = {
    "understat": UNDERSTAT_FEATURES,
    "sofifa": SOFIFA_FEATURES,
    "both": UNDERSTAT_FEATURES + SOFIFA_FEATURES,
}

# Categorical columns, one-hot encoded for Random Forest and linear regression.
CATEGORICAL = ["position", "league", "year"]

# Seed of the original notebook: RandomForestRegressor(random_state=1).
RANDOM_STATE = 1


def design_matrix(merged, feature_set):
    """Return ``X`` (features + one-hot columns) and ``y`` (weekly wage)."""
    features = FEATURE_SETS[feature_set]
    final = pd.concat(
        [merged[features + [TARGET]]]
        + [pd.get_dummies(merged[col]) for col in CATEGORICAL],
        axis=1,
    )
    X = final.drop(TARGET, axis=1)
    X.columns = [str(c) for c in X.columns]
    y = final[TARGET]
    return X, y


def random_forest(random_state=RANDOM_STATE):
    """Default scikit-learn Random Forest (100 trees, all features at each split)."""
    return RandomForestRegressor(random_state=random_state)


def linear_regression():
    return LinearRegression()


def catboost(random_state=0):
    """Default CatBoost regressor (1,000 iterations; seed 0 is CatBoost's default)."""
    from catboost import CatBoostRegressor

    return CatBoostRegressor(random_seed=random_state, verbose=0, allow_writing_files=False)


def catboost_inputs(merged, feature_set):
    """CatBoost takes the categorical columns as they are (no one-hot encoding)."""
    features = FEATURE_SETS[feature_set]
    X = merged[features + CATEGORICAL].copy()
    for col in CATEGORICAL:
        X[col] = X[col].astype(str)
    y = merged[TARGET]
    cat_features = list(range(len(features), len(features) + len(CATEGORICAL)))
    return X, y, cat_features


def rmse(y_true, y_pred):
    return np.sqrt(np.mean((np.asarray(y_true) - np.asarray(y_pred)) ** 2))


def fit_predict(model_name, merged, feature_set, random_state=None):
    """Fit one model on all player-seasons; return (model, X, y, predictions)."""
    if model_name == "catboost":
        X, y, cat_features = catboost_inputs(merged, feature_set)
        model = catboost(0 if random_state is None else random_state)
        model.fit(X, y, cat_features=cat_features)
    else:
        X, y = design_matrix(merged, feature_set)
        if model_name == "random_forest":
            model = random_forest(RANDOM_STATE if random_state is None else random_state)
        elif model_name == "linear_regression":
            model = linear_regression()
        else:
            raise ValueError(f"Unknown model: {model_name}")
        model.fit(X, y)
    return model, X, y, model.predict(X)


def cross_validated_rmse(model_name, merged, feature_set, splits, random_state=None):
    """Out-of-sample error: fit on the training folds, predict the held-out fold.

    ``splits`` is an iterable of (train_index, test_index) pairs (positions in
    ``merged``). Returns the RMSE over all held-out predictions and the RMSE of
    each fold. This is an addition to the original study, which only reports
    the training error.
    """
    if model_name == "catboost":
        X, y, cat_features = catboost_inputs(merged, feature_set)
    else:
        X, y = design_matrix(merged, feature_set)
    pred = np.empty(len(y))
    fold_rmse = []
    for train, test in splits:
        if model_name == "catboost":
            model = catboost(0 if random_state is None else random_state)
            model.fit(X.iloc[train], y.iloc[train], cat_features=cat_features)
        elif model_name == "random_forest":
            model = random_forest(RANDOM_STATE if random_state is None else random_state)
            model.fit(X.iloc[train], y.iloc[train])
        elif model_name == "linear_regression":
            model = linear_regression()
            model.fit(X.iloc[train], y.iloc[train])
        else:
            raise ValueError(f"Unknown model: {model_name}")
        pred[test] = model.predict(X.iloc[test])
        fold_rmse.append(rmse(y.iloc[test], pred[test]))
    return rmse(y, pred), fold_rmse


def importances(model, X):
    """Mean decrease in impurity of a fitted Random Forest, with its spread across trees."""
    mean = pd.Series(model.feature_importances_, index=X.columns)
    std = pd.Series(
        np.std([tree.feature_importances_ for tree in model.estimators_], axis=0),
        index=X.columns,
    )
    return pd.DataFrame({"importance": mean, "std": std}).sort_values(
        "importance", ascending=False
    )
