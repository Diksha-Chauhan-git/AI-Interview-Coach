"""Claude-powered questions and evaluation, with a clearly labelled offline fallback."""
import json, os, urllib.request
from pathlib import Path
from questions import QUESTIONS
from nlp_analysis import analyze_answer
from ml_scoring import calculate_score

env=Path(__file__).with_name(".env")
if env.exists():
    for line in env.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip().strip("\"'"))

def has_ai():
    return bool(os.getenv("ANTHROPIC_API_KEY"))

def ask(system,prompt,tokens):
    body={"model":os.getenv("ANTHROPIC_MODEL","claude-sonnet-5-6"),"max_tokens":tokens,"system":system,"messages":[{"role":"user","content":prompt}]}
    req=urllib.request.Request("https://api.anthropic.com/v1/messages",json.dumps(body).encode(),{"content-type":"application/json","x-api-key":os.environ["ANTHROPIC_API_KEY"],"anthropic-version":"2023-06-01"})
    with urllib.request.urlopen(req,timeout=90) as r:
        return "".join(b.get("text","") for b in json.load(r)["content"]).strip()

def bank(cfg):
    c=cfg["category"]
    return QUESTIONS.get(c) or [q for group in zip(*QUESTIONS.values()) for q in group]

def next_question(cfg,history):
    """Returns (question, source)."""
    if has_ai():
        try:
            system="You are a professional, warm job interviewer. Reply with ONE spoken question only. If the last answer was vague or interesting, ask a follow-up. Never repeat a question."
            return ask(system,json.dumps({"setup":cfg,"history":history},ensure_ascii=False),1000),"AI"
        except Exception as exc:
            print("AI question failed:",exc)
    asked={h["question"] for h in history}
    left=[q for q in bank(cfg) if q not in asked]
    return (left or bank(cfg))[0],"Offline question bank"

def heuristic(history):
    analyses=[]
    for h in history:
        a=analyze_answer(h["answer"]); a["score"]=calculate_score(a); analyses.append(a)
    return analyses,"Heuristic (length, sentences, fillers). Not AI; relevance and accuracy are not judged."

def evaluate(cfg,history):
    """Returns (analyses, source)."""
    basic,note=heuristic(history)
    if not has_ai(): return basic,note
    try:
        system='Evaluate interview answers on relevance, structure, technical accuracy, clarity, completeness and examples. Judge only the words. Reply with only a JSON array, one object per answer: {"score":0-100,"strengths":"","weaknesses":"","improved":"","followup":""}. Write in the interview language.'
        text=ask(system,json.dumps({"setup":cfg,"answers":history},ensure_ascii=False),8000)
        items=json.loads(text[text.index("["):text.rindex("]")+1])
        if len(items)!=len(history): raise ValueError("incomplete evaluation")
        for a,x in zip(basic,items):
            a.update(score=max(0,min(100,int(x["score"]))),tips=[f"{k.title()}: {x.get(k,'')}" for k in ("strengths","weaknesses","improved","followup")])
        return basic,"AI evaluation (Claude)"
    except Exception as exc:
        return basic,f"{note} AI evaluation failed: {exc}"
