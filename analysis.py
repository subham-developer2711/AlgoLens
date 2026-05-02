import json
import re
from datetime import datetime
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans


def process_data(filepath):

    # ---------------------------
    # LOAD DATA
    # ---------------------------
    with open(filepath, encoding="utf-8") as f:
        raw_data = json.load(f)

    processed = []

    # ---------------------------
    # EXTRACT + TIME ANALYSIS
    # ---------------------------
    for item in raw_data:

        if "title" not in item:
            continue

        title = item["title"].replace("Watched ", "").lower()

        # default time category
        time_cat = "unknown"

        if "time" in item:
            try:
                dt = datetime.fromisoformat(item["time"].replace("Z", "+00:00"))
                hour = dt.hour

                if 0 <= hour <= 5:
                    time_cat = "late_night"
                elif 6 <= hour <= 12:
                    time_cat = "morning"
                elif 13 <= hour <= 18:
                    time_cat = "afternoon"
                else:
                    time_cat = "evening"
            except:
                pass

        processed.append({
            "title": title,
            "time_category": time_cat
        })

    # ---------------------------
    # KEYWORD CATEGORY FUNCTION
    # ---------------------------
    def keyword_category(title):
        if any(w in title for w in ["python", "sql", "tutorial", "code", "study"]):
            return "education"
        elif any(w in title for w in ["meme", "funny", "comedy"]):
            return "entertainment"
        elif any(w in title for w in ["gym", "fitness", "health"]):
            return "health"
        else:
            return "other"

    for item in processed:
        item["keyword_cat"] = keyword_category(item["title"])

    # ---------------------------
    # ML CLUSTERING
    # ---------------------------
    titles = [item["title"] for item in processed]

    def clean_words(text):
        return re.findall(r"[a-z]+", text.lower())

    vectorizer = TfidfVectorizer(
        stop_words=[
            "how","what","why","when","where","which",
            "best","top","video","watch",
            "the","a","an","to","of","in","for","and","is","on"
        ],
        max_df=0.7,
        min_df=2
    )

    X = vectorizer.fit_transform(titles)

    kmeans = KMeans(n_clusters=3, random_state=42)
    labels = kmeans.fit_predict(X)

    # ---------------------------
    # AUTO-NAMING CLUSTERS
    # ---------------------------
    cluster_names = {}

    for cluster in set(labels):

        cluster_titles = [
            titles[i] for i in range(len(titles)) if labels[i] == cluster
        ]

        words = []
        for t in cluster_titles:
            words.extend(clean_words(t))

        stopwords = {
            "how","what","why","when","where","which","with","You",
            "best","top","video","watch",
            "the","a","an","to","of","in","for","and","is","on"
        }

        filtered = [w for w in words if w not in stopwords and len(w) > 2]

        if len(filtered) == 0:
            cluster_names[cluster] = "Misc"
        else:
            top_word = Counter(filtered).most_common(1)[0][0]
            cluster_names[cluster] = top_word.capitalize()

    # ---------------------------
    # ASSIGN FINAL CATEGORY
    # ---------------------------
    for i in range(len(processed)):
        processed[i]["cluster_cat"] = cluster_names[labels[i]]

    # ---------------------------
    # FINAL CATEGORY MERGE
    # ---------------------------
    for item in processed:
        if item["keyword_cat"] != "other":
            item["category"] = item["keyword_cat"]
        else:
            item["category"] = item["cluster_cat"]

    # ---------------------------
    # ANALYTICS
    # ---------------------------
    total = len(processed)

    category_counts = Counter([x["category"] for x in processed])
    time_counts = Counter([x["time_category"] for x in processed])

    dominant_category = category_counts.most_common(1)[0][0]

    productive = ["education", "health"]

    productive_count = sum(
        1 for x in processed if x["category"] in productive
    )

    productivity_score = round((productive_count / total) * 100, 2)

    late_night_ratio = time_counts.get("late_night", 0) / total

    doom_score = round(
        (1 - productivity_score / 100) * 70 + late_night_ratio * 30,
        2
    )

    # ---------------------------
    # RECOMMENDATION
    # ---------------------------
    if late_night_ratio > 0.3:
        suggestion = "Reduce late-night scrolling."
    elif productivity_score < 40:
        suggestion = "Increase educational content."
    else:
        suggestion = "Good balance. Maintain it."
    import numpy as np

    def clean(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, dict):
            return {k: clean(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [clean(v) for v in obj]
        return obj
    # ---------------------------
    # OUTPUT
    # ---------------------------
    return {
        "dominant_category": dominant_category,
        "productivity_score": productivity_score,
        "doom_score": doom_score,
        "category_distribution": dict(category_counts),
        "time_distribution": dict(time_counts),
        "recommendation": suggestion
    }


# ---------------------------
# TEST RUN
# ---------------------------
if __name__ == "__main__":
    result = process_data("watch-history.json")
    print(json.dumps(result, indent=4))

