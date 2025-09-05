

# 📖 JurisRag – Legal Retrieval and Question Answering System

## 🚀 Overview

JurisRag is a **hybrid retrieval + reasoning system** designed to answer legal queries using case law documents.
It combines **semantic search**, **keyword search**, and **structured SQL queries**, and then uses **multi-model generation with an LLM judge** to deliver final grounded answers.

---

## 📂 Project Pipeline (till Step-7)

### **1. Data Preparation**

* Collected case law judgments (PDFs → JSONL chunks).
* Each judgment was **split into chunks** and enriched with metadata (`case_id`, `year`, `court`, `jurisdiction`, etc.).
* Saved as `enhanced_chunks.jsonl`.
* Inserted into both:

  * **Elasticsearch** (for keyword search).
  * **Pinecone** (for vector/semantic search).
  * **SQLite DB** (for structured queries).

---

### **2. Embedding Model**

* Used **OpenAI `text-embedding-3-small`** for generating embeddings.
* Stored embeddings in Pinecone index `jurisrag-legal`.

---

### **3. Elasticsearch Setup**

* Created index `jurisrag-legal` with mappings for text + metadata.
* Bulk inserted all JSONL chunks.
* Verified with sample keyword queries (`arbitration`, etc.).

---

### **4. Hybrid Retrieval**

* Implemented **dual search**:

  * Pinecone semantic search → top-k results by meaning.
  * Elasticsearch keyword search → top-k results by exact keyword match.
* Normalized and combined results.
* Output: a **hybrid ranked list of relevant case chunks**.

---

### **5. SQL Database (Structured Retrieval)**

* Created `jurisrag.db` (SQLite).
* Stored same chunks into a `chunks` table.
* Columns include: `case_id, case_number, file_name, year, courts, jurisdiction, statutes, reliefs, outcomes, legal_concepts, text`.

---

### **6. Text-to-SQL Module**

* Implemented `text_to_sql.py` to convert **natural language → SQL**.
* Uses **LLM (gpt-4.1-nano)** with:

  * Whitelisted table/columns.
  * Forbidden operations (insert, update, delete, etc.).
  * SQL validation before execution.
* Executes SQL on SQLite DB and returns JSON results.
* Example:

  ```sql
  SELECT COUNT(DISTINCT case_id)
  FROM chunks
  WHERE legal_concepts LIKE '%arbitration%'
    AND year BETWEEN 1950 AND 1960
  ```

---

### **7. Multi-Model Answer Generation**

* Two retrieval sources:

  * **Hybrid retrieval results** (Pinecone + ES).
  * **SQL results** (structured statistics).
* These are passed to **multiple generator models**:

  * `llama3-8b-8192`
  * `nova-micro`
  * `gemini-2.5-flash`
* Each generates a candidate explanation.
* A **judge model (`gpt-4.1-nano`)** evaluates candidates against evidence and picks the best or merges them.
* Output: **Final natural language answer** that includes both **principles** (from chunks) and **statistics** (from SQL).

---

## ⚙️ Example Query Flow

**User Query:**

> “Explain arbitration principles in Indian law between 1950–1960.”

1. **Hybrid Retrieval** → Pinecone + ES return chunks from arbitration cases (1950–1960).
2. **SQL Query** → Counts distinct arbitration cases in that period.
3. **Generators** → Draft answers combining retrieved texts + SQL results.
4. **Judge Model** → Chooses the most accurate explanation.
5. **Final Answer** → A grounded explanation of arbitration principles, with references to case counts/statutes.

---

## ✅ Completed Steps

* [x] Data preparation (chunking + metadata).
* [x] Embedding with OpenAI.
* [x] Pinecone index setup.
* [x] Elasticsearch setup + indexing.
* [x] Hybrid retrieval pipeline.
* [x] SQLite DB setup.
* [x] Text-to-SQL module with retries + validation.
* [x] Multi-model generation & judge evaluation (Step-7).

---

## 🔜 Next Steps

* [ ] Build **answer formatting layer** (structured citations, highlights).
* [ ] Add **user-facing API/Frontend**.
* [ ] Optimize retrieval fusion (RRF or weighted scoring).
* [ ] Logging + evaluation metrics.

---

# Juris_Rag
