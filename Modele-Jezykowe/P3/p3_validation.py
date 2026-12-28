import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

def fit(X, y, C, weights=None):
    scaler = StandardScaler().fit(X, sample_weight=weights)
    clf = LogisticRegression(C=C, max_iter=3000, random_state=42)
    clf.fit(scaler.transform(X), y, sample_weight=weights)
    return scaler, clf

def select(base, labels, train, val, aug, owners):
    if len(owners) != len(aug) or not set(owners) <= set(train) or set(train) & set(val):
        raise ValueError("Niedozwolony podział")
    X = np.concatenate([base[train], aug])
    y = np.r_[labels[train], labels[owners]]
    rows = []
    for C in (.01, .1, 1., 10.):
        for weight in (.25, .5, 1.) if len(aug) else (1.,):
            w = np.r_[np.ones(len(train)), np.full(len(aug), weight)]
            scaler, clf = fit(X, y, C, w)
            acc = accuracy_score(labels[val], clf.predict(scaler.transform(base[val])))
            rows.append(dict(C=C, weight=weight, validation=float(acc)))
    return max(rows, key=lambda r:r["validation"]), rows

def final_test(base, labels, train, val, test, config, aug, owners):
    joined = np.r_[train, val]
    if not set(owners) <= set(train) or len(owners) != len(aug) or set(joined) & set(test):
        raise ValueError("Niedozwolony podział")
    X = np.concatenate([base[joined], aug])
    y = np.r_[labels[joined], labels[owners]]
    w = np.r_[np.ones(len(joined)), np.full(len(aug), config["weight"])]
    scaler, clf = fit(X, y, config["C"], w)
    pred = clf.predict(scaler.transform(base[test]))
    return dict(accuracy=float(accuracy_score(labels[test], pred)), correct=int((pred==labels[test]).sum()),
                n=len(test), f1=float(f1_score(labels[test], pred, zero_division=0)),
                confusion_matrix=confusion_matrix(labels[test], pred, labels=[0,1]).tolist())
