# run_all_experiments.py
# 一键运行 Benchmark + 三组消融实验

import os
import re
import csv
import json
import time
import shutil
from pathlib import Path
from typing import List, Dict, Any

try:
    import pandas as pd
except Exception:
    pd = None

from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

try:
    from langchain_chroma import Chroma
except Exception:
    from langchain_community.vectorstores import Chroma

try:
    import config_data as config
    EMBEDDING_MODEL = getattr(config, "embedding_model_name", "text-embedding-v1")
    CHAT_MODEL = getattr(config, "chat_model_name", "qwen3-max")
except Exception:
    EMBEDDING_MODEL = "text-embedding-v1"
    CHAT_MODEL = "qwen3-max"

from prompts import SIMPLE_PROMPT, STRONG_PROMPT, JUDGE_PROMPT

ROOT = Path(__file__).resolve().parent
BENCHMARK_PATH = ROOT / "benchmark_tsl_agent.jsonl"
RESULT_DIR = ROOT / "benchmark_results"
KB_SOURCE_DIR = ROOT / "kb_sources"
DB_DIR = ROOT / "experiment_dbs"

RESULT_DIR.mkdir(exist_ok=True)
KB_SOURCE_DIR.mkdir(exist_ok=True)
DB_DIR.mkdir(exist_ok=True)

CONDITIONS = [
    {"name": "A_no_rag_simple_prompt", "use_rag": False, "prompt": "simple", "db_path": None, "description": "无RAG + 普通Prompt"},
    {"name": "B_full_rag_simple_prompt", "use_rag": True, "prompt": "simple", "db_path": "./chroma_db", "fallback_db_path": str(DB_DIR / "full"), "source_folder": str(KB_SOURCE_DIR / "full"), "description": "完整RAG + 普通Prompt"},
    {"name": "C_concept_only_strong_prompt", "use_rag": True, "prompt": "strong", "db_path": str(DB_DIR / "concept_only"), "source_folder": str(KB_SOURCE_DIR / "concept_only"), "description": "仅理解性知识库 + 强Prompt"},
    {"name": "D_code_only_strong_prompt", "use_rag": True, "prompt": "strong", "db_path": str(DB_DIR / "code_only"), "source_folder": str(KB_SOURCE_DIR / "code_only"), "description": "仅代码示例库 + 强Prompt"},
    {"name": "E_full_rag_strong_prompt", "use_rag": True, "prompt": "strong", "db_path": "./chroma_db", "fallback_db_path": str(DB_DIR / "full"), "source_folder": str(KB_SOURCE_DIR / "full"), "description": "完整RAG + 强Prompt"},
]

def load_benchmark(path: Path) -> List[Dict[str, Any]]:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    return items

def get_txt_files(folder: Path) -> List[Path]:
    if not folder.exists():
        return []
    return sorted(folder.rglob("*.txt"))

def chroma_has_data(persist_dir: str, embedding) -> bool:
    try:
        if not persist_dir or not Path(persist_dir).exists():
            return False
        db = Chroma(persist_directory=persist_dir, embedding_function=embedding)
        return db._collection.count() > 0
    except Exception:
        return False

def build_db_from_folder(source_folder: str, persist_dir: str, embedding) -> bool:
    source_folder = Path(source_folder)
    persist_dir = Path(persist_dir)
    files = get_txt_files(source_folder)
    if not files:
        print(f"[跳过建库] {source_folder} 中没有 txt 文件")
        return False
    if persist_dir.exists():
        shutil.rmtree(persist_dir)
    docs = []
    for file in files:
        try:
            text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = file.read_text(encoding="gbk", errors="ignore")
        docs.append(Document(page_content=text, metadata={"source": str(file), "filename": file.name}))
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150, separators=["\n\n", "\n", "。", "；", ";", " ", ""])
    chunks = splitter.split_documents(docs)
    print(f"[建库] {source_folder} -> {persist_dir}, 原文档 {len(docs)} 个, chunks {len(chunks)} 个")
    Chroma.from_documents(documents=chunks, embedding=embedding, persist_directory=str(persist_dir))
    return True

def ensure_condition_db(cond: Dict[str, Any], embedding) -> str | None:
    if not cond.get("use_rag"):
        return None
    db_path = cond.get("db_path")
    fallback = cond.get("fallback_db_path")
    source_folder = cond.get("source_folder")
    if db_path and chroma_has_data(db_path, embedding):
        print(f"[使用已有知识库] {cond['name']} -> {db_path}")
        return db_path
    if fallback and chroma_has_data(fallback, embedding):
        print(f"[使用备用知识库] {cond['name']} -> {fallback}")
        return fallback
    target = fallback or db_path
    if source_folder and target:
        ok = build_db_from_folder(source_folder, target, embedding)
        if ok and chroma_has_data(target, embedding):
            return target
    print(f"[警告] 条件 {cond['name']} 没有可用知识库，将跳过该条件")
    return None

def retrieve_context(question: str, db_path: str, embedding, k: int = 6) -> str:
    if not db_path:
        return "无相关参考资料。"
    db = Chroma(persist_directory=db_path, embedding_function=embedding)
    docs = db.similarity_search(question, k=k)
    if not docs:
        return "无相关参考资料。"
    parts = []
    for idx, doc in enumerate(docs):
        meta = doc.metadata or {}
        parts.append(f"【参考资料{idx+1}】\n来源：{meta.get('filename', meta.get('source', ''))}\n内容：\n{doc.page_content}\n")
    return "\n\n".join(parts)

def call_llm(llm, system_prompt: str, question: str, max_retries: int = 2) -> str:
    last_err = None
    for attempt in range(max_retries + 1):
        try:
            res = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=question)])
            return res.content if hasattr(res, "content") else str(res)
        except Exception as e:
            last_err = e
            print(f"[LLM调用失败] attempt={attempt+1}: {e}")
            time.sleep(2)
    return f"[ERROR] {last_err}"

def extract_json(text: str) -> Dict[str, Any] | None:
    try:
        return json.loads(text)
    except Exception:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            return None
    return None

def heuristic_score(item: Dict[str, Any], answer: str) -> Dict[str, Any]:
    required = item.get("required_keywords", [])
    forbidden = item.get("forbidden_patterns", [])
    ans_lower = answer.lower()
    req_hits = sum(1 for k in required if str(k).lower() in ans_lower)
    req_score = req_hits / max(len(required), 1)
    forbidden_hits = [f for f in forbidden if str(f).lower() in ans_lower]
    if item["type"] in ["code", "code_review"]:
        structure = all(x.lower() in ans_lower for x in ["function", "begin", "end"])
        no_forbidden = len(forbidden_hits) == 0
        total = 0
        total += 1 if structure else 0
        total += min(req_score * 2, 2)
        total += 1 if no_forbidden else max(0, 1 - 0.25 * len(forbidden_hits))
        total += 1 if "function" in ans_lower else 0.5
        total = min(max(total, 0), 5)
    else:
        total = min(max(req_score * 5, 0), 5)
    return {"total_score": round(total, 2), "forbidden_issues": forbidden_hits, "short_comment": "heuristic fallback score"}

def judge_answer(llm, item: Dict[str, Any], answer: str) -> Dict[str, Any]:
    prompt = JUDGE_PROMPT.format(
        question=item["question"],
        qtype=item["type"],
        expected_points=json.dumps(item.get("expected_points", []), ensure_ascii=False),
        required_keywords=json.dumps(item.get("required_keywords", []), ensure_ascii=False),
        forbidden_patterns=json.dumps(item.get("forbidden_patterns", []), ensure_ascii=False),
        answer=answer
    )
    raw = call_llm(llm, "你是严格的JSON评测器。", prompt, max_retries=1)
    parsed = extract_json(raw)
    if not parsed or "total_score" not in parsed:
        parsed = heuristic_score(item, answer)
        parsed["judge_raw"] = raw
    return parsed

def summarize(rows: List[Dict[str, Any]]):
    by_cond, by_cond_type = {}, {}
    for r in rows:
        cond, qtype, score = r["condition"], r["type"], float(r.get("score", 0))
        by_cond.setdefault(cond, []).append(score)
        by_cond_type.setdefault((cond, qtype), []).append(score)
    summary_cond = [{"condition": c, "n": len(s), "avg_score": round(sum(s)/len(s), 3), "min_score": round(min(s), 3), "max_score": round(max(s), 3)} for c, s in by_cond.items()]
    summary_type = [{"condition": c, "type": t, "n": len(s), "avg_score": round(sum(s)/len(s), 3)} for (c,t), s in by_cond_type.items()]
    return summary_cond, summary_type

def write_csv(path: Path, rows: List[Dict[str, Any]]):
    if not rows:
        return
    keys = list(rows[0].keys())
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)

def main():
    print("=== TSL Agent Benchmark & Ablation Runner ===")
    print(f"Embedding model: {EMBEDDING_MODEL}")
    print(f"Chat model: {CHAT_MODEL}")
    benchmark = load_benchmark(BENCHMARK_PATH)
    embedding = DashScopeEmbeddings(model=EMBEDDING_MODEL)
    llm = ChatTongyi(model=CHAT_MODEL)

    active_conditions = []
    for cond in CONDITIONS:
        cond = cond.copy()
        if cond.get("use_rag"):
            resolved_db = ensure_condition_db(cond, embedding)
            if not resolved_db:
                continue
            cond["resolved_db_path"] = resolved_db
        else:
            cond["resolved_db_path"] = None
        active_conditions.append(cond)

    print("\n将运行以下条件：")
    for c in active_conditions:
        print(f"- {c['name']}: {c['description']} | db={c.get('resolved_db_path')}")

    detailed_rows, md_lines = [], ["# TSL Agent Benchmark Results\n"]
    for cond in active_conditions:
        cond_name = cond["name"]
        prompt_template = STRONG_PROMPT if cond.get("prompt") == "strong" else SIMPLE_PROMPT
        db_path = cond.get("resolved_db_path")
        md_lines.append(f"\n\n## 条件：{cond_name}\n说明：{cond['description']}\n")
        for idx, item in enumerate(benchmark):
            print(f"\n[{cond_name}] {idx+1}/{len(benchmark)} {item['id']} {item['subtype']}")
            q = item["question"]
            context = "无相关参考资料。"
            if cond.get("use_rag"):
                try:
                    context = retrieve_context(q, db_path, embedding, k=6)
                except Exception as e:
                    context = f"检索失败：{e}"
                    print("[检索失败]", e)
            system_prompt = prompt_template.format(context=context)
            answer = call_llm(llm, system_prompt, q)
            judge = judge_answer(llm, item, answer)
            score = float(judge.get("total_score", 0))
            detailed_rows.append({
                "condition": cond_name, "condition_desc": cond["description"],
                "id": item["id"], "type": item["type"], "subtype": item["subtype"],
                "question": q, "score": score,
                "forbidden_issues": json.dumps(judge.get("forbidden_issues", []), ensure_ascii=False),
                "short_comment": judge.get("short_comment", ""), "answer": answer
            })
            md_lines.append(f"\n### {item['id']}｜{item['subtype']}｜得分：{score}\n")
            md_lines.append(f"**题目：** {q}\n\n**回答：**\n\n{answer}\n\n**评语：** {judge.get('short_comment', '')}\n")
            time.sleep(0.5)

    summary_cond, summary_type = summarize(detailed_rows)
    with open(RESULT_DIR / "detailed_results.jsonl", "w", encoding="utf-8") as f:
        for r in detailed_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    write_csv(RESULT_DIR / "detailed_results.csv", detailed_rows)
    write_csv(RESULT_DIR / "summary_by_condition.csv", summary_cond)
    write_csv(RESULT_DIR / "summary_by_condition_and_type.csv", summary_type)
    (RESULT_DIR / "answers_markdown.md").write_text("\n".join(md_lines), encoding="utf-8")
    if pd is not None:
        try:
            with pd.ExcelWriter(RESULT_DIR / "benchmark_results.xlsx") as writer:
                pd.DataFrame(detailed_rows).to_excel(writer, sheet_name="detailed", index=False)
                pd.DataFrame(summary_cond).to_excel(writer, sheet_name="summary_condition", index=False)
                pd.DataFrame(summary_type).to_excel(writer, sheet_name="summary_type", index=False)
        except Exception as e:
            print("[Excel输出失败，可忽略]", e)
    print("\n=== 完成 ===")
    print(f"结果目录：{RESULT_DIR}")
    print("重点看：summary_by_condition.csv、summary_by_condition_and_type.csv、answers_markdown.md")

if __name__ == "__main__":
    main()