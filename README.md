
# Nepal Election Assistant 🇳🇵

A Retrieval-Augmented Generation (RAG) application that helps users understand Nepal's electoral system, election procedures, constitutional provisions, and election-related information through natural-language questions.

The application retrieves relevant information from a collection of Nepal-specific reference documents and uses an LLM to generate answers grounded in those documents, with source citations.

## Screenshots

### Home Page

![Home Page](screenshots/Home.png)

### Example 1: Question and Answer

**Question 1**

![Question 1](screenshots/Q1.png)

**Generated Answer**

![Answer 1](screenshots/Ans1.png)

**Additional Answer Details**

![Additional Answer Details](screenshots/Ans1%281%29.png)

### Example 2: Question and Answer

**Question 2**

![Question 2](screenshots/Q2.png)

**Generated Answer**

![Answer 2](screenshots/Ans2.png)

### PDF Reference Viewer

Users can access and view the original reference documents directly through the application.

![PDF Viewer](screenshots/pdf_viewer.png)

---

## Features

- **Document-based question answering:** Answers questions using Nepal-specific electoral and constitutional documents.
- **Retrieval-Augmented Generation:** Retrieves relevant document chunks before generating responses.
- **Source citations:** Provides document filenames and page numbers to help users verify information.
- **Structure-aware chunking:** Uses article- and clause-aware chunking for the Constitution of Nepal.
- **Semantic search:** Uses sentence embeddings and FAISS for similarity-based retrieval.
- **PDF reference access:** Allows users to view and download original reference documents.
- **Interactive interface:** Built with Streamlit for a simple conversational experience.
- **Context-grounded responses:** Instructs the LLM to answer using the retrieved reference material rather than unsupported external information.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| PDF Processing | PyMuPDF |
| Text Processing | Python, tiktoken |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector Database | FAISS |
| LLM | openai/gpt-oss-20b |
| LLM API | Groq |
| Numerical Processing | NumPy |

## Knowledge Base

The knowledge base contains four English-language documents related to Nepal's electoral system and governance.

| Document | Pages |
|---|---:|
| Resource Manual on Electoral Systems in Nepal | 54 |
| Nepal General Elections FAQs (2026) | 10 |
| Constitution of Nepal (Second Amendment, English) | 202 |
| Election Literacy Handbook (YFD) | 173 |
| **Total** | **439** |

These documents provide information about electoral systems, election procedures, the Election Commission, constitutional provisions, and election-related topics.

## System Architecture

The application follows a Retrieval-Augmented Generation (RAG) architecture.

```text
                  User Question
                        |
                        v
                 Streamlit Interface
                        |
                        v
                 Query Embedding
                        |
                        v
                FAISS Similarity Search
                        |
                        v
               Relevant Document Chunks
                        |
                        v
                  Prompt Construction
                        |
                        v
                  Groq LLM API
                        |
                        v
                Generated Answer
                        |
                        v
              Answer with Citations
```

### 1. Document Ingestion

- Loads PDF documents using PyMuPDF.
- Extracts text page by page.
- Applies text cleaning to reduce extraction artifacts.
- Preserves document filenames and page metadata.

### 2. Text Chunking

A hybrid chunking strategy is used:

- **Constitution of Nepal:** Structure-aware chunking based on articles and clauses. This helps preserve the relationships between constitutional provisions, including articles that span multiple PDF pages.
- **Other documents:** Fixed-size chunking using 500 tokens with 100-token overlap.

The final experimental collection contains 606 chunks.

### 3. Embedding Generation

The `sentence-transformers/all-MiniLM-L6-v2` model converts document chunks into 384-dimensional vector embeddings.

Embeddings are normalized before being stored in FAISS.

### 4. Vector Indexing and Retrieval

FAISS uses an `IndexFlatIP` index to perform similarity search using inner product on normalized embeddings.

The retrieval pipeline also considers neighboring chunks from the same document to provide additional context when relevant.

### 5. Answer Generation

The retrieved chunks are combined with the user's question to construct a prompt.

The Groq API provides access to `openai/gpt-oss-20b`, which generates an answer using the retrieved context.

The generation prompt emphasizes:
- Factual and context-grounded responses.
- Coverage of relevant retrieved provisions.
- Accurate document and page citations.
- Avoidance of unsupported claims.

## Project Structure

```text
Nepal-Election/
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   ├── raw/
│   └── processed/
│       ├── cleaned_all_pages.json
│       ├── structure_aware_chunks.json
│       ├── structure_aware_embeddings.npy
│       ├── structure_aware_embedding_info.json
│       └── structure_aware_index.faiss
│
├── screenshots/
│
├── src/
│   ├── ingestion/
│   │   ├── pdf_loader.py
│   │   ├── cleaner.py
│   │   └── pipeline.py
│   │
│   ├── chunking/
│   │   ├── base.py
│   │   ├── fixed_size.py
│   │   ├── structure_aware.py
│   │   ├── pipeline.py
│   │   └── structure_aware_pipeline.py
│   │
│   ├── retrieval/
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   ├── comparison_retriever.py
│   │   ├── final_retriever.py
│   │   └── structure_aware_index_pipeline.py
│   │
│   ├── generation/
│   │   ├── prompts.py
│   │   └── generator.py
│   │
│   └── qa_pipeline.py
│
├── evaluation/
│   ├── README.md
│   ├── retrieval_eval.py
│   ├── compare_chunking_retrieval.py
│   ├── run_answer_generation.py
│   └── evaluate_answers.py
│
└── scripts/
```

*The structure above highlights the main application and pipeline files; generated evaluation results and other supporting scripts are not all shown.*

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/ishansuwal/Nepal-Election.git
cd Nepal-Election
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not commit your `.env` file or expose your API key.

### 5. Add Reference Documents

The application uses four PDF documents as its knowledge base. These original documents are not stored in this GitHub repository to keep the repository lightweight and avoid GitHub's file-size restrictions.

Users must download the documents and place them inside the `data/raw/` directory before running the document ingestion and indexing pipelines.

| Document | Source |
|---|---|
| Resource Manual on Electoral Systems in Nepal | [Download PDF - National Democratic Institute (NDI)](https://www.ndi.org/sites/default/files/1618_np_electionmanualPDF_5.pdf) |
| Nepal General Elections FAQs (2026) | [Download PDF - International Foundation for Electoral Systems (IFES)](https://www.ifes.org/sites/default/files/2026-03/2026_Nepal_General%20Elections%20FAQs.pdf) |
| Constitution of Nepal (Second Amendment, English) | [Nepal Law Commission](https://lawcommission.gov.np/content/13437/nepal-s-constitution/) |
| Election Literacy Handbook (YFD) | [Download - Youth in Federal Discourse (YFD)](https://yfd.org.np/digital-electoral-literacy-handbook/) |

### Required Directory Structure

After downloading the documents, place them in the following directory:

```text
data/
└── raw/
    ├── 1618_np_electionmanualPDF_5.pdf
    ├── 2026_Nepal_General Elections FAQs.pdf
    ├── Constitution of Nepal (2nd amd. English)_xf33zb3.pdf
    └── English version- YFD Handbook.pdf
```

**Note:** The filenames above correspond to the filenames expected by the current project pipeline. Rename downloaded files if necessary.


### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

## Evaluation

The project evaluates both retrieval performance and answer generation quality.

### Retrieval Evaluation

Two batches of manually prepared questions were used to compare the baseline fixed-size chunking approach against the hybrid structure-aware approach.

The evaluation uses:

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- Hit Rate@K

Combined results across both question batches:

| Metric | K | Baseline | Structure-Aware |
|---|---:|---:|---:|
| Precision | 5 | 0.140 | 0.180 |
| Recall | 5 | 0.650 | 0.733 |
| MRR | 5 | 0.525 | 0.543 |
| Hit Rate | 5 | 0.650 | 0.750 |
| Precision | 10 | 0.090 | 0.105 |
| Recall | 10 | 0.850 | 0.846 |
| MRR | 10 | 0.553 | 0.563 |
| Hit Rate | 10 | 0.850 | 0.900 |
| Precision | 20 | 0.048 | 0.055 |
| Recall | 20 | 0.875 | 0.863 |
| MRR | 20 | 0.556 | 0.563 |
| Hit Rate | 20 | 0.900 | 0.900 |

The hybrid approach showed modest improvements in precision, MRR, and hit rate, particularly at K=5. Recall improvements were not consistent across all K values.

### Answer Generation Evaluation

Generated answers were evaluated using:

- Correctness
- Faithfulness
- Answer relevancy
- Citation accuracy

An LLM-based evaluator scored 20 answers, followed by a manual audit of five selected questions.

After manual corrections to the audited scores, the adjusted average evaluation results were:

| Metric | Adjusted Average |
|---|---:|
| Correctness | 4.65 / 5 |
| Faithfulness | 4.80 / 5 |
| Answer Relevancy | 4.65 / 5 |
| Citation Accuracy | 4.85 / 5 |
| **Overall** | **4.74 / 5** |

These results are based on a relatively small evaluation dataset and should be interpreted accordingly.

More details about the evaluation methodology and experimental results are available in [`evaluation/README.md`](evaluation/README.md).

## Limitations

- The knowledge base is limited to the four included reference documents.
- Responses depend on the quality and completeness of the retrieved context.
- The system may fail to retrieve relevant information for some question formulations.
- The evaluation dataset is relatively small and may not represent the full range of real-world user questions.
- PDF text extraction can introduce formatting artifacts.
- The application should not be treated as an authoritative source of legal advice.

## Future Improvements

- Expand the knowledge base with additional official election-related documents.
- Improve retrieval performance through query expansion and reranking.
- Add support for Nepali-language documents.
- Expand the evaluation dataset with more diverse real-world questions.
- Improve handling of questions requiring information from multiple documents.
- Explore more advanced retrieval and generation techniques.

## Disclaimer

This application is an educational and informational project. Its responses are generated from the available reference documents and may be incomplete or inaccurate.

The application should not be considered a substitute for official Election Commission publications, legal documents, or professional legal advice.

## Author

**Ishan Suwal**

---

If you find this project useful, consider giving the repository a ⭐.
