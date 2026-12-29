def calculate_score(analysis):
    # Transparent starter rubric, not a trained predictive model.
    score = round(
        analysis["fluency"] * 0.35 +
        analysis["structure"] * 0.40 +
        analysis["vocabulary"] * 0.25
    )
    return max(0, min(100, score))

def rating_label(score):
    if score >= 80:
        return "Strong"
    if score >= 60:
        return "Developing well"
    return "Needs practice"
