"""KindLink AI recommender: TF-IDF + cosine similarity (content-based NLP)."""
import math
import re
from collections import Counter
from difflib import get_close_matches

# Demo descriptions used for matching. Confirm each with the organisation before real use.
PROFILES = {
    1: "child education school health youth skill livelihood women",
    2: "clothes donation disaster relief rural material flood blanket",
    3: "food meal hunger school children nutrition lunch",
    4: "child rights education protection health nutrition",
    5: "orphan child care adoption shelter medical",
    6: "education disability students support community",
    7: "women girls shelter safety counselling education child",
    8: "counselling mental emotional support community",
    9: "education school kit volunteer village tree environment",
    10: "cancer patient medical health care support",
    11: "child education hope school underprivileged",
    12: "food hunger ration meal relief surplus",
    13: "animal rescue wildlife dog cat injured environment",
    14: "creche childcare construction worker child nutrition education",
    15: "hiv children shelter care education health",
}
SYNONYMS = {
    "study": "education", "books": "education", "teach": "education", "kids": "child",
    "children": "child", "meals": "meal", "eat": "food", "hungry": "hunger",
    "clothing": "clothes", "animals": "animal", "dogs": "dog", "cats": "cat",
    "trees": "tree", "plant": "tree", "hospital": "medical", "sick": "patient",
    "woman": "women", "girl": "girls", "orphans": "orphan", "students": "school",
}
STOP = {"i", "want", "to", "the", "a", "an", "and", "for", "in", "of", "help", "donate", "with", "my", "some", "near", "pune",
        "need", "needs", "needy", "give", "please", "who", "is", "are", "me", "on", "at", "people", "ngo",
        "something", "support", "work", "would", "like", "can", "looking"}

# Everyday, Hindi and Marathi words mapped to words used in PROFILES.
SYNONYMS.update({
    "school": "school education", "learn": "education", "learning": "education",
    "tuition": "education", "shiksha": "education", "shikshan": "education",
    "khana": "food meal", "anna": "food meal", "jevan": "food meal",
    "ration": "ration food", "starving": "hunger food", "leftover": "surplus food",
    "kid": "child", "baccha": "child", "bacche": "child", "mule": "child",
    "mahila": "women", "ladies": "women", "female": "women",
    "abuse": "safety counselling", "violence": "safety counselling",
    "kapde": "clothes", "garments": "clothes", "sweater": "clothes blanket",
    "blankets": "blanket", "floods": "flood disaster", "earthquake": "disaster relief",
    "puppy": "dog animal", "kitten": "cat animal", "pet": "animal",
    "bird": "animal wildlife", "stray": "animal rescue",
    "depression": "mental counselling", "depressed": "mental counselling",
    "anxiety": "mental counselling", "stress": "mental counselling",
    "lonely": "emotional support", "tumor": "cancer", "chemo": "cancer",
    "doctor": "medical health", "medicine": "medical health",
    "ill": "patient medical", "disabled": "disability", "blind": "disability",
    "deaf": "disability", "handicapped": "disability",
    "environmental": "environment", "nature": "environment", "green": "environment tree",
    "plantation": "tree environment", "sapling": "tree environment",
    "daycare": "creche childcare", "labourer": "worker", "adopt": "adoption",
    "parentless": "orphan", "job": "livelihood skill", "training": "skill",
})


# SAMPLE need levels (food %, money %). Invented for the demo, not real NGO data.
NEEDS = {1: (30, 70), 2: (25, 60), 3: (90, 80), 4: (40, 65), 5: (55, 75),
         6: (20, 50), 7: (60, 70), 8: (10, 45), 9: (15, 40), 10: (35, 85),
         11: (45, 55), 12: (95, 75), 13: (65, 70), 14: (70, 60), 15: (75, 90)}
NEED_WORDS = {"need", "needs", "urgent", "money", "fund", "funds", "donation", "donate", "rank", "ranked", "top", "best"}


def priority(result):
    """Relevance comes first; need adds at most 5 points to separate close matches."""
    return result["match"] + 0.025 * (result["food"] + result["money"])


def singular(word):
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def normalise(word, vocabulary):
    """Map a word to profile words, allowing plurals and small spelling mistakes."""
    for form in (word, singular(word)):
        if form in SYNONYMS:
            return SYNONYMS[form].split()
        if form in vocabulary:
            return [form]
    if len(word) >= 4:
        close = get_close_matches(word, list(vocabulary) + list(SYNONYMS), n=1, cutoff=0.8)
        if close:
            return SYNONYMS.get(close[0], close[0]).split()
    return [word]


def tokens(text, vocabulary):
    words = re.findall(r"[a-z]+", text.lower())
    return [t for w in words if w not in STOP for t in normalise(w, vocabulary)]


def recommend(query, ngos, top_n=3):
    texts = {n["id"]: re.findall(r"[a-z]+", (PROFILES.get(n["id"], "") + " " + n["location"]).lower())
             for n in ngos}
    vocabulary = {w for words in texts.values() for w in words if w not in STOP}
    docs = {i: Counter(w for w in words if w not in STOP) for i, words in texts.items()}
    df = Counter(word for doc in docs.values() for word in doc)
    idf = {w: math.log((1 + len(docs)) / (1 + c)) + 1 for w, c in df.items()}

    def vector(counts):
        return {w: c * idf[w] for w, c in counts.items() if w in idf}

    q = vector(Counter(tokens(query, vocabulary)))
    q_len = math.sqrt(sum(v * v for v in q.values()))
    results = []
    for ngo in ngos:
        d = vector(docs[ngo["id"]])
        d_len = math.sqrt(sum(v * v for v in d.values()))
        shared = sorted(set(q) & set(d))
        if not shared:
            continue
        score = sum(q[w] * d[w] for w in shared) / (q_len * d_len)
        results.append({"id": ngo["id"], "name": ngo["name"], "location": ngo["location"],
                        "match": round(score * 100), "reason": ", ".join(shared)})
    words = set(re.findall(r"[a-z]+", query.lower()))
    if not results and words & NEED_WORDS:
        # No specific cause was named, so rank everyone by need alone.
        results = [{"id": n["id"], "name": n["name"], "location": n["location"],
                    "match": 0, "reason": "highest need"} for n in ngos]
    for r in results:
        r["food"], r["money"] = NEEDS.get(r["id"], (0, 0))
    return sorted(results, key=priority, reverse=True)[:top_n]
