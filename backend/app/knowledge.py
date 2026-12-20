import json,re,unicodedata
from pathlib import Path
DATA=Path(__file__).resolve().parents[1]/"data"/"knowledge.json"
def articles():return json.loads(DATA.read_text(encoding="utf-8"))
def words(text):
    return set(re.findall(r"\w+",unicodedata.normalize("NFKC",text).casefold()))
def retrieve(topic,text):
    candidates=[a for a in articles() if a["topic"]==topic]
    # Scope by classified topic; rank with bilingual keyword overlap.
    return sorted(candidates,key=lambda a:(-len(words(text)&words(" ".join(a["keywords"]))),a["id"]))[:3]
def compose(choice,entries,language):
    selected={a["id"]:a for a in entries}
    ids=list(dict.fromkeys(choice.source_ids))
    if not choice.can_answer or not ids or any(i not in selected for i in ids):return None,[]
    evidence=[selected[i] for i in ids]
    if language=="ar":
        opening={"neutral":"مرحباً، شكراً لتواصلك معنا.","empathetic":"مرحباً، نعتذر عن الإزعاج.","friendly":"أهلاً وسهلاً، يسعدنا مساعدتك."}[choice.opening]
        closing={"offer_help":"يمكننا مساعدتك في حال وجود استفسار آخر.","follow_up":"يمكن لفريقنا متابعة طلبك بعد المراجعة.","none":""}[choice.closing]
    elif language=="en":
        opening={"neutral":"Hello, thank you for contacting us.","empathetic":"Hello, we are sorry for the inconvenience.","friendly":"Hi, happy to help!"}[choice.opening]
        closing={"offer_help":"Please let us know if you have another question.","follow_up":"Our team can follow up after review.","none":""}[choice.closing]
    else:return None,[]
    return "\n\n".join(part for part in [opening,*[a[language] for a in evidence],closing] if part),evidence
