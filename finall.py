# finall.py
import json
from openai import OpenAI
from embeddings.embeddings import hybrid_retrieve
from text_sql.text_to_sql import ask_llm_for_sql, execute_sql


# ---------------- CONFIG ----------------
OPENAI_CONFIG = {
    "api_key": "sk-Z6rAzMELcOVJO0T9FjLjZw",   # replace with your key
    "base_url": "https://apidev.navigatelabsai.com",
    "judge_model": "gpt-4.1-nano",
    "generator_models": ["llama3-8b-8192", "nova-micro", "gemini-2.5-flash"]
}

# --- Client ---
client = OpenAI(api_key=OPENAI_CONFIG["api_key"], base_url=OPENAI_CONFIG["base_url"])

# --- Multi-model generation ---
def generate_with_model(model, query, context, sql_results):
    messages = [
        {"role": "system", "content": "You are a helpful legal assistant."},
        {"role": "user", "content": f"Question: {query}\n\nContext:\n{context}\n\nStructured Data:\n{json.dumps(sql_results, indent=2)}"}
    ]
    resp = client.chat.completions.create(model=model, messages=messages, max_tokens=500)
    return resp.choices[0].message.content.strip()

# --- Judge with RACC (Relevance, Accuracy, Completeness, Clarity) ---
def judge_answers(query, context, sql_results, answers):
    judge_prompt = f"""
You are an impartial judge evaluating multiple candidate answers to a legal question.

The user asked:
{query}

Context (retrieved from Pinecone + Elasticsearch):
{context}

SQL Results (from structured DB query):
{json.dumps(sql_results, indent=2)}

Candidate Answers (from different models):
{json.dumps(answers, indent=2)}

Your evaluation criteria:
1. **Relevance** – Does the answer directly address the user's question using the provided context/SQL data?
2. **Accuracy** – Are the legal principles and facts correct and consistent with the evidence provided?
3. **Completeness** – Does the answer cover all key aspects of the query, not leaving out important parts?
4. **Clarity** – Is the answer clear, well-structured, and easy to understand?

Task:
- Compare the candidate answers along these dimensions.
- Either **select the single best answer** OR **merge the best parts** into a unified response.
- Do NOT add extra commentary or reasoning in your reply.
- Return only the final improved answer.
"""
    resp = client.chat.completions.create(
        model=OPENAI_CONFIG["judge_model"],
        messages=[{"role": "system", "content": "You are a fair and rigorous evaluator."},
                  {"role": "user", "content": judge_prompt}],
        max_tokens=400
    )
    return resp.choices[0].message.content.strip()

# --- Full pipeline ---
def pipeline(query):
    print(f"\n🔎 Query: {query}")

    # 1. Retrieval
    retrieved = hybrid_retrieve(query)
    context = "\n\n".join([doc["text"][:400] for doc in retrieved])

    # 2. SQL
    sql = ask_llm_for_sql(query)
    sql_results = execute_sql(sql)

    # 3. Candidate answers
    answers = {}
    for model in OPENAI_CONFIG["generator_models"]:
        try:
            answers[model] = generate_with_model(model, query, context, sql_results)
        except Exception as e:
            answers[model] = f"[Error from {model}: {e}]"

    # 4. Judge picks best
    final = judge_answers(query, context, sql_results, answers)

    print("\n✅ Final Answer:\n", final)
    return final

if __name__ == "__main__":
    pipeline("Explain arbitration principles in Indian law between 1950 and 1960")
