"""ReWear Update 2 evaluation: listing auto-tagger on Kaggle Fashion Product Images (styles.csv).

Task: from an item's short title (productDisplayName), predict the tags Resell Studio needs:
  category (articleType), colour (baseColour) and occasion (usage).
Compared on the same 20% held-out test split (stratified by category, seed 42):
  1. Majority baseline   - always predict the most common label.
  2. Keyword rules       - Update 1 style: pick a label whose name appears in the title.
  3. ML tagger           - TF-IDF (word + char n-grams) + logistic regression.
Also measures a human-review rule: auto-accept a tag only when the model's confidence >= 0.80.
Run: python evaluate_tagger.py path/to/styles.csv
"""
import json, re, sys
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline, make_union
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

SEED, THRESH = 42, 0.80
path = sys.argv[1] if len(sys.argv) > 1 else "../data/styles.csv"
raw = pd.read_csv(path, on_bad_lines="skip")
n_raw = len(raw)
df = raw[raw.masterCategory.isin(["Apparel", "Footwear", "Accessories"])]
df = df.dropna(subset=["productDisplayName", "articleType", "baseColour", "usage"])
df = df[df.usage != "NA"]
# drop very rare labels so every class appears in train and test
for col in ["articleType", "baseColour", "usage"]:
    vc = df[col].value_counts(); df = df[df[col].isin(vc[vc >= 20].index)]
df = df.reset_index(drop=True)
train, test = train_test_split(df, test_size=0.2, random_state=SEED, stratify=df.articleType)

def keyword_rule(titles, labels, fallback):
    # longest label name found in the title wins (so "Casual Shoes" beats "Shoes")
    labs = sorted(labels, key=len, reverse=True)
    pats = [(l, re.compile(r"\b" + re.escape(l.lower()).replace(r"\ ", r"\s*") + r"s?\b")) for l in labs]
    out = []
    for t in titles:
        t = str(t).lower(); hit = next((l for l, p in pats if p.search(t)), None)
        out.append(hit or fallback)
    return out

def model():
    feats = make_union(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                       TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True))
    return make_pipeline(feats, LogisticRegression(max_iter=2000, C=5))

def scores(y, p):
    return {"accuracy": round(accuracy_score(y, p), 4), "macro_f1": round(f1_score(y, p, average="macro", zero_division=0), 4)}

results = {"data": {"rows_in_csv_loaded": int(n_raw), "rows_used": int(len(df)), "train": int(len(train)), "test": int(len(test)),
                    "classes": {c: int(df[c].nunique()) for c in ["articleType", "baseColour", "usage"]}}, "tasks": {}}
for col, name in [("articleType", "category"), ("baseColour", "colour"), ("usage", "occasion")]:
    maj = train[col].mode()[0]
    r = {"majority_label": maj, "majority": scores(test[col], [maj] * len(test)),
         "keyword_rules": scores(test[col], keyword_rule(test.productDisplayName, train[col].unique(), maj))}
    m = model().fit(train.productDisplayName, train[col])
    proba = m.predict_proba(test.productDisplayName); pred = m.classes_[proba.argmax(1)]; conf = proba.max(1)
    r["ml_tagger"] = scores(test[col], pred)
    unseen = ~test.productDisplayName.str.lower().isin(set(train.productDisplayName.str.lower())).values
    r["ml_tagger_unseen_titles_only"] = dict(scores(test[col][unseen], pred[unseen]), share_of_test=round(unseen.mean(), 4))
    keep = conf >= THRESH
    r["human_review_at_0.80"] = {"auto_accepted_share": round(keep.mean(), 4),
        "accuracy_auto_accepted": round(accuracy_score(test[col][keep], pred[keep]), 4),
        "accuracy_sent_to_human": round(accuracy_score(test[col][~keep], pred[~keep]), 4) if (~keep).any() else None}
    # per-class for occasion (imbalanced)
    if col == "usage":
        r["per_class_f1"] = dict(zip(m.classes_, np.round(f1_score(test[col], pred, labels=m.classes_, average=None), 3).tolist()))
        r["test_class_counts"] = test[col].value_counts().to_dict()
    # a few errors for the talk
    err = test[pred != test[col].values].assign(pred=pred[pred != test[col].values])
    r["example_errors"] = err[["productDisplayName", col, "pred"]].head(6).values.tolist()
    results["tasks"][name] = r
print(json.dumps(results, indent=2))
json.dump(results, open("evaluation_results.json", "w"), indent=2)
