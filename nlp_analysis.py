import re

FILLER_WORDS = {"um", "uh", "like", "basically", "actually", "you know"}

def analyze_answer(text):
    words = re.findall(r"\b[\w']+\b", text.lower())
    count = len(words)
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    filler_count = sum(words.count(w) for w in FILLER_WORDS)
    long_words = sum(1 for w in words if len(w) >= 10)
    grammar_hint = "Your response is very short; add context and an example." if count < 25 else "Good response length. Check that each sentence is clear."
    relevance_hint = "Connect your answer directly to the question and include a specific example."
    if count >= 40 and len(sentences) >= 2:
        relevance_hint = "Your answer has some development. Make the key point clear at the beginning."
    fluency = max(0, min(100, 100 - filler_count * 8 - (15 if count < 10 else 0)))
    structure = max(20, min(100, 45 + len(sentences) * 12 + (15 if count >= 35 else 0)))
    vocabulary = max(20, min(100, 55 + long_words * 3))
    return {
        "word_count": count,
        "sentence_count": len(sentences),
        "filler_count": filler_count,
        "fluency": fluency,
        "structure": structure,
        "vocabulary": vocabulary,
        "tips": [grammar_hint, relevance_hint]
    }
