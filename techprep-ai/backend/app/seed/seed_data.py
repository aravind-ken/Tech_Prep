"""Idempotent seed script for TechPrep AI.

Populates PostgreSQL tables with realistic technologies, categories, topics,
questions (all difficulties & types), tags, code examples, follow-ups, options,
references, and sample user progress/bookmark/practice records.

Run from backend directory:
    python -m app.seed.seed_data
"""

from datetime import datetime, timedelta, timezone
import json

from sqlalchemy import select

from app.core.config import settings
from app.core.db.session import SessionLocal, create_tables
from app.core.security import hash_password
from app.models import (
    AuditLog,
    Bookmark,
    Category,
    CategoryVisibility,
    DifficultyLevel,
    PracticeAnswer,
    PracticeSession,
    PracticeSessionStatus,
    PracticeSessionType,
    Question,
    QuestionCodeExample,
    QuestionFollowup,
    QuestionOption,
    QuestionProgress,
    QuestionProgressStatus,
    QuestionReference,
    QuestionStatus,
    QuestionTag,
    QuestionType,
    Tag,
    Technology,
    TechnologyVisibility,
    Topic,
    User,
    UserNote,
    UserRole,
)


SEED_TREE = [
    {
        "name": "Python Engineer",
        "slug": "python-engineer",
        "description": "Core Python, concurrency, typing, internals, and backend performance.",
        "icon": "code",
        "colour": "blue",
        "display_order": 1,
        "categories": [
            {
                "name": "Core Python & Concurrency",
                "description": "GIL, asyncio, generators, decorators, and memory model.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Asyncio & Concurrency",
                        "description": "Event loops, tasks, coroutines, threading vs multiprocessing.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Explain the Python GIL and when to use asyncio vs threading vs multiprocessing.",
                                "short_answer": "The GIL allows only one thread to execute Python bytecode at a time. Use asyncio for high-concurrency I/O, threading for blocking I/O libraries, and multiprocessing for CPU-bound workloads.",
                                "detailed_answer": "In CPython, the Global Interpreter Lock (GIL) protects internal memory management (reference counting) by ensuring only one native thread executes Python bytecode at any instant. For I/O-bound tasks (HTTP calls, database queries), threads and asyncio both release the wait time efficiently; asyncio scales to thousands of concurrent connections on one thread with low overhead. For CPU-bound tasks (image processing, ML preprocessing), spawn separate processes via multiprocessing or ProcessPoolExecutor so each process has its own GIL and CPU core.",
                                "practical_example": "import asyncio\n\nasync def fetch_all(urls):\n    return await asyncio.gather(*(fetch(u) for u in urls))",
                                "real_world_use_case": "FastAPI services handling thousands of concurrent database and LLM API calls with asyncio while offloading PDF parsing to worker processes.",
                                "common_mistakes": "Running blocking requests.get() or heavy NumPy loops directly inside an async def endpoint, which stalls the entire event loop.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["python", "concurrency", "performance"],
                                "code_example": {
                                    "language": "python",
                                    "title": "Concurrent HTTP fetch with asyncio.gather",
                                    "source_code": "import asyncio\n\nasync def work(n: int) -> int:\n    await asyncio.sleep(0.1)\n    return n * 2\n\nasync def main():\n    results = await asyncio.gather(*(work(i) for i in range(5)))\n    print(results)\n\nasyncio.run(main())",
                                    "expected_output": "[0, 2, 4, 6, 8]",
                                    "explanation": "All five coroutines run concurrently on the event loop in ~0.1s instead of ~0.5s.",
                                },
                                "followup": {
                                    "followup_question": "How does PEP 703 (free-threaded Python 3.13+) change this trade-off?",
                                    "followup_answer": "Optional free-threaded builds disable the GIL using per-object locking and biased reference counting, allowing true multi-core threading at some single-thread overhead.",
                                },
                                "reference": {
                                    "title": "Python asyncio Documentation",
                                    "source_url": "https://docs.python.org/3/library/asyncio.html",
                                },
                            },
                            {
                                "question": "Debug a memory leak caused by unawaited coroutines and unbounded asyncio.create_task calls.",
                                "short_answer": "Store weak/bounded references to background tasks, use asyncio.Semaphore or TaskGroup, and handle exceptions inside tasks so they don't accumulate or fail silently.",
                                "detailed_answer": "In Python, asyncio keeps only a weak reference to tasks created with create_task(), or conversely an app list holding finished tasks indefinitely leaks memory. Under high load without backpressure, spawning tasks per request causes unbounded RAM growth. Fix it using asyncio.Semaphore to cap concurrency, asyncio.TaskGroup for structured cancellation, and a done callback that discards finished tasks from a tracking set.",
                                "practical_example": "sem = asyncio.Semaphore(20)\nasync def bounded_call(item):\n    async with sem:\n        return await process(item)",
                                "real_world_use_case": "Rate-limiting outbound webhook deliveries or embedding generation jobs in a backend worker.",
                                "common_mistakes": "Ignoring task exceptions until process shutdown or spawning millions of tasks without queueing.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.DEBUGGING,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 8,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["python", "concurrency", "debugging"],
                            },
                        ],
                    },
                    {
                        "name": "Generators & Memory",
                        "description": "Lazy evaluation, iterators, yield, and memory optimization.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Write a generator function to stream and filter large log files without loading them into memory.",
                                "short_answer": "Yield matching lines one at a time while iterating over the open file object inside a context manager.",
                                "detailed_answer": "A file object in Python is already a lazy line iterator. Wrapping it in a generator function lets you chain transformations (parsing, filtering, batching) with O(1) memory regardless of file size.",
                                "practical_example": "def iter_errors(path: str):\n    with open(path, 'r', encoding='utf-8') as f:\n        for line in f:\n            if 'ERROR' in line:\n                yield line.strip()",
                                "real_world_use_case": "Ingesting multi-gigabyte JSONL datasets or server logs in ETL pipelines.",
                                "common_mistakes": "Calling f.readlines() or wrapping the generator in list(...) unnecessarily.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.CODING,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["python", "performance"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Data Structures & APIs",
                "description": "FastAPI, SQLAlchemy, caching, and Python data structures.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Dictionaries & Hashing",
                        "description": "Hash tables, time complexity, and mutable key pitfalls.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Which built-in Python type CANNOT be used as a dictionary key?",
                                "short_answer": "list (because it is mutable and unhashable).",
                                "detailed_answer": "Dictionary keys must be hashable—meaning their hash value never changes during their lifetime. Immutable types like str, int, and tuples of hashable elements are valid keys, whereas mutable containers like list, dict, and set raise TypeError: unhashable type.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.MULTIPLE_CHOICE,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["python"],
                                "options": [
                                    ("tuple of ints (1, 2)", False, "Tuples containing only hashable elements are immutable and hashable."),
                                    ("list [1, 2]", True, "Lists are mutable and do not implement __hash__, so they cannot be dict keys."),
                                    ("frozenset({1, 2})", False, "frozenset is immutable and hashable."),
                                    ("str 'hello'", False, "Strings are immutable and hashable."),
                                ],
                            },
                        ],
                    },
                    {
                        "name": "SQLAlchemy & FastAPI",
                        "description": "Dependency injection, sessions, N+1 queries, and Pydantic v2.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How do you identify and fix N+1 query issues in SQLAlchemy?",
                                "short_answer": "Enable SQL echo/logging to spot repeated SELECTs per parent row, then fix with selectinload() or joinedload().",
                                "detailed_answer": "An N+1 query happens when you load N parent records and lazy-load a relationship for each one, triggering N extra database round trips. Use selectinload() for one-to-many / many-to-many collections to emit a single WHERE id IN (...) query, and joinedload() for many-to-one / one-to-one relationships.",
                                "practical_example": "stmt = select(Technology).options(selectinload(Technology.categories))",
                                "real_world_use_case": "API list endpoints rendering nested category and topic counts with low latency.",
                                "common_mistakes": "Using joinedload() on large collections without .unique(), duplicating rows in memory.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["python", "sql", "performance"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "AI Engineer",
        "slug": "ai-engineer",
        "description": "Machine learning systems, deep learning, evaluation, and production AI.",
        "icon": "brain",
        "colour": "purple",
        "display_order": 2,
        "categories": [
            {
                "name": "ML Fundamentals",
                "description": "Bias-variance, regularization, metrics, and data leakage.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Evaluation Metrics",
                        "description": "Precision, recall, F1, ROC-AUC, and imbalanced datasets.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Your fraud detection model has 99.5% accuracy but misses 80% of actual fraud. How do you diagnose and fix it?",
                                "short_answer": "Accuracy is misleading on imbalanced classes; switch to PR-AUC/Recall/F1, adjust classification threshold, calibrate probabilities, and use class weighting or resampling.",
                                "detailed_answer": "When fraud is 0.5% of transactions, predicting 'not fraud' always yields 99.5% accuracy. Evaluate using Precision-Recall AUC, Recall@K, and cost-sensitive business metrics. Tune the decision threshold on a validation set, inspect feature leakage and data drift, and compare class_weight='balanced' with focal loss or gradient boosted trees.",
                                "real_world_use_case": "Payment risk pipelines, medical triage models, and spam/abuse classifiers.",
                                "common_mistakes": "Resampling the test set along with the training set, inflating validation metrics.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 7,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["ai", "evaluation"],
                            },
                        ],
                    },
                    {
                        "name": "Feature Engineering",
                        "description": "Encoding, scaling, leakage prevention, and feature stores.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Describe a production ML project you delivered and how you handled training-serving skew.",
                                "short_answer": "Highlight the problem framing, shared feature transformations, offline/online parity checks, shadow deployment, and drift monitoring.",
                                "detailed_answer": "Strong answers walk through problem definition, baseline model, reusable feature pipelines shared across training and inference (e.g., Feature Store or versioned sklearn/Spark transforms), canary rollout, latency/cost constraints, and automated alerting for input drift and prediction degradation.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.PROJECT_EXPERIENCE,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 10,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["ai", "system-design"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Deep Learning & Training",
                "description": "Transformers, attention, optimization, and GPU efficiency.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Transformer Architecture",
                        "description": "Self-attention, positional encoding, KV cache, and scaling.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Explain scaled dot-product attention and why we divide by sqrt(d_k).",
                                "short_answer": "Scaling by sqrt(d_k) keeps dot-product variance near 1 so softmax does not saturate into tiny gradients.",
                                "detailed_answer": "Attention(Q, K, V) = softmax((QK^T) / sqrt(d_k)) V. When key dimension d_k is large, dot products grow proportionally in variance, pushing softmax inputs into extreme regions where gradients vanish. Dividing by sqrt(d_k) stabilizes training dynamics.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["ai", "llm"],
                            },
                        ],
                    },
                    {
                        "name": "Inference Optimization",
                        "description": "Quantization, KV caching, batching, and latency tuning.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How does KV caching accelerate autoregressive LLM decoding, and what is its memory bottleneck?",
                                "short_answer": "KV caching stores past keys and values so each token only computes its own Q/K/V instead of recomputing the whole prefix; memory grows linearly with batch size, layers, and sequence length.",
                                "detailed_answer": "Without KV caching, generating N tokens requires O(N^2) attention projections across the prompt and generated tokens. Caching K and V reduces per-step computation to O(N) attention reads. At scale, KV cache dominates GPU VRAM—techniques like Grouped-Query Attention (GQA), PagedAttention (vLLM), and FP8 KV quantization mitigate this.",
                                "difficulty": DifficultyLevel.EXPERT,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Staff",
                                "estimated_reading_minutes": 10,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["ai", "llm", "performance"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Generative AI Engineer",
        "slug": "generative-ai-engineer",
        "description": "LLMs, prompting, structured outputs, guardrails, and fine-tuning.",
        "icon": "sparkles",
        "colour": "cyan",
        "display_order": 3,
        "categories": [
            {
                "name": "LLMs & Prompt Engineering",
                "description": "Structured output, temperature, few-shot prompting, and safety.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Structured Outputs",
                        "description": "JSON schemas, tool calling, retries, and validation.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "How do you guarantee reliable JSON structured outputs from an LLM in production?",
                                "short_answer": "Use native schema-constrained decoding / tool calling, validate with Pydantic, and retry with error feedback on transient schema failures.",
                                "detailed_answer": "Prefer provider-native JSON Schema / structured output modes over prompt-only instructions. Validate parsed JSON with Pydantic v2 (strict types, enums, bounds), log malformed responses, and cap retry attempts with exponential backoff and a deterministic fallback path.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["llm", "genai"],
                            },
                        ],
                    },
                    {
                        "name": "Guardrails & Safety",
                        "description": "Prompt injection defense, PII redaction, and output filters.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Design a defense-in-depth architecture against prompt injection in a tool-using AI assistant.",
                                "short_answer": "Separate untrusted data from instructions, enforce least-privilege tool scopes, require human approval for destructive actions, validate arguments deterministically, and audit all tool calls.",
                                "detailed_answer": "Prompt injection cannot be solved by system prompts alone. Isolate retrieved external text as untrusted data, restrict tool permissions per user RBAC scope, enforce strict server-side parameter validation, require explicit user confirmation before state-changing actions, scan outputs for secret leakage, and maintain immutable audit logs.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.SYSTEM_DESIGN,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 10,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["llm", "genai", "system-design"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Fine-Tuning & Evaluation",
                "description": "LoRA, QLoRA, DPO, LLM-as-a-judge, and regression testing.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "PEFT & LoRA",
                        "description": "Low-rank adaptation, rank selection, and fine-tuning vs RAG.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "When should you choose RAG over LoRA fine-tuning (or combine both)?",
                                "short_answer": "Use RAG for frequently changing facts and source citations; use LoRA fine-tuning to teach format, tone, or domain-specific reasoning patterns.",
                                "detailed_answer": "RAG injects fresh, auditable knowledge at inference time without retraining and supports access control per document. Fine-tuning updates model weights to internalize style, specialized syntax, or compact latency-sensitive behavior. Combining both gives grounded facts with tailored output formatting.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["llm", "rag", "genai"],
                            },
                        ],
                    },
                    {
                        "name": "LLM Evaluation",
                        "description": "Golden datasets, pairwise judges, faithfulness, and CI gates.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How would you build an automated CI evaluation pipeline for an enterprise GenAI app?",
                                "short_answer": "Curate a versioned golden dataset, run deterministic checks plus calibrated LLM-as-a-judge rubrics on every prompt/model change, and track latency/cost regressions.",
                                "detailed_answer": "Combine unit tests (schema validity, citation links, latency budgets) with semantic evaluations (faithfulness, groundedness, answer relevance) on 100–500 representative queries. Mitigate judge bias by swapping pair order, calibrating against human labels, and running evaluation gates before production promotion.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.SYSTEM_DESIGN,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 9,
                                "status": QuestionStatus.DRAFT,
                                "is_frequently_asked": False,
                                "tags": ["llm", "evaluation", "genai"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "RAG Engineer",
        "slug": "rag-engineer",
        "description": "Retrieval-augmented generation, embeddings, hybrid search, and reranking.",
        "icon": "database",
        "colour": "green",
        "display_order": 4,
        "categories": [
            {
                "name": "Retrieval & Embeddings",
                "description": "Dense vectors, BM25 hybrid search, HNSW indexing, and ACL filtering.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Hybrid Search",
                        "description": "Combining dense embeddings with BM25 via RRF.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Why does hybrid search (BM25 + dense vectors) outperform pure vector search for enterprise docs?",
                                "short_answer": "BM25 nails exact identifiers, error codes, and acronyms, while dense vectors capture semantic meaning. Combining them with Reciprocal Rank Fusion improves recall.",
                                "detailed_answer": "Pure vector similarity can miss exact SKU numbers, API flags, or rare domain terms. Lexical BM25 excels at exact token matching, while embeddings excel at paraphrasing and conceptual similarity. Merging both ranked lists with Reciprocal Rank Fusion (RRF) and optionally applying a cross-encoder reranker consistently boosts top-k precision.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["rag", "embeddings"],
                            },
                        ],
                    },
                    {
                        "name": "Vector Databases",
                        "description": "HNSW vs IVF, metadata filtering, and multi-tenant isolation.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Design a multi-tenant RAG system serving 10,000 organizations with strict document access control.",
                                "short_answer": "Enforce tenant_id and ACL metadata filtering at the vector index pre-filter layer (never post-filter), isolate encryption keys/namespaces where required, and audit retrieval logs.",
                                "detailed_answer": "Every ingested chunk carries tenant_id, document_id, and allowed_role_ids. Queries authenticate the caller, resolve authorized scopes on the backend, and pass mandatory pre-filters into pgvector/Qdrant/Pinecone. Cache embeddings and query results strictly keyed by tenant + permission hash to prevent cross-tenant leakage.",
                                "difficulty": DifficultyLevel.EXPERT,
                                "question_type": QuestionType.SYSTEM_DESIGN,
                                "experience_level": "Staff",
                                "estimated_reading_minutes": 12,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["rag", "system-design", "embeddings"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Chunking & Reranking",
                "description": "Semantic chunking, contextual retrieval, and cross-encoders.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Chunking Strategies",
                        "description": "Fixed-size, recursive, markdown-aware, and parent-child chunks.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Write a Python function for overlapping recursive chunking that preserves paragraph boundaries.",
                                "short_answer": "Split by paragraph/sentence separators first, pack chunks up to max_chars, and carry over tail overlap between adjacent chunks.",
                                "detailed_answer": "Good chunking balances retrieval granularity (small focused vectors) with generation context (complete paragraphs/tables). Split structurally on headers/paragraphs first, fall back to sentences/characters only for oversized blocks, and preserve overlap so boundary facts aren't severed.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.CODING,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 8,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["rag", "python"],
                            },
                        ],
                    },
                    {
                        "name": "Cross-Encoder Reranking",
                        "description": "Bi-encoder vs cross-encoder latency and recall trade-offs.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "What is the key advantage of a two-stage retrieve-then-rerank pipeline?",
                                "short_answer": "Fast bi-encoder retrieval narrows millions of chunks to top 50, then an accurate cross-encoder scores query-document pairs jointly for the final top 5.",
                                "detailed_answer": "Bi-encoders encode query and document separately, enabling fast ANN search. Cross-encoders attend across query and document tokens together, capturing fine-grained relevance at higher compute cost—ideal as a second stage over 20–100 candidates.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["rag", "evaluation"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "LangChain",
        "slug": "langchain",
        "description": "LCEL runnables, tool calling, structured output, tracing, and retrievers.",
        "icon": "layers",
        "colour": "indigo",
        "display_order": 5,
        "categories": [
            {
                "name": "Chains & LCEL",
                "description": "Runnable interfaces, streaming, batching, and fallbacks.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "LCEL Runnables",
                        "description": "Composing prompts, models, parsers, and fallbacks.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Explain how LCEL RunnableParallel, streaming, and .with_fallbacks() improve production reliability.",
                                "short_answer": "LCEL standardizes invoke/batch/stream/astream across components, runs independent branches concurrently, and automatically fails over to backup models on errors.",
                                "detailed_answer": "By expressing pipelines as Runnables, LangChain gives you unified async execution, token streaming through output parsers, automatic batching, tracing hooks, and declarative fallbacks (e.g., primary model -> secondary provider on 429/5xx).",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["langchain", "llm"],
                            },
                        ],
                    },
                    {
                        "name": "Callbacks & Tracing",
                        "description": "Observability, token accounting, and latency breakdowns.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "A LangChain endpoint suddenly spiked from 1.2s to 9s P95 latency. How do you debug it?",
                                "short_answer": "Inspect span traces for retrieval vs LLM time-to-first-token, check retry storms or bloated context windows, and profile serial tool calls.",
                                "detailed_answer": "Break down end-to-end traces into embedding latency, vector DB query time, reranker latency, LLM TTFT, and output token count. Common culprits are silent exponential retries, context growth from unpruned chat history, or sequential tool invocations that can run in parallel.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.DEBUGGING,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 8,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["langchain", "debugging", "performance"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Agents & Tools",
                "description": "Tool schemas, error recovery, and memory strategies.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Tool Calling",
                        "description": "Designing clear tool schemas and handling invalid args.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "What makes a good tool definition for LLM function calling?",
                                "short_answer": "Clear action-oriented names, concise descriptions explaining when to use/not use the tool, strict typed schemas with enums, and actionable error strings returned to the model.",
                                "detailed_answer": "LLMs choose tools strictly from metadata. Keep descriptions unambiguous, constrain inputs with Pydantic/JSON Schema enums and defaults, avoid overlapping tools, and return structured recovery hints on validation failures so the model can self-correct safely.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["langchain", "agents"],
                            },
                        ],
                    },
                    {
                        "name": "Memory Management",
                        "description": "Windowed buffers, summarization, and semantic memory.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How do you prevent chat history from exceeding an LLM context window in long sessions?",
                                "short_answer": "Combine a sliding window of recent turns with rolling summaries and selective retrieval of older relevant facts.",
                                "detailed_answer": "Never append unbounded transcripts to prompts. Keep the system instructions and last K turns verbatim, asynchronously summarize older turns, store durable user facts separately, and enforce a hard token budget before calling the model.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["langchain", "llm"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "LangGraph",
        "slug": "langgraph",
        "description": "Stateful agent graphs, cycles, checkpointing, and human-in-the-loop.",
        "icon": "git-branch",
        "colour": "orange",
        "display_order": 6,
        "categories": [
            {
                "name": "State Graphs & Checkpointing",
                "description": "Typed state, reducers, persistence, and interrupts.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "State & Reducers",
                        "description": "TypedDict state schemas and concurrent update reducers.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Why does LangGraph use reducers (like add_messages) on graph state fields?",
                                "short_answer": "Reducers define how partial state updates returned by nodes merge into existing state—especially when parallel branches update the same key.",
                                "detailed_answer": "By default, a node returning {'count': 1} overwrites the previous value. Attaching a reducer via Annotated[list[BaseMessage], add_messages] tells LangGraph to append/deduplicate messages safely, enabling deterministic merging across parallel fan-out/fan-in branches.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["langgraph", "agents"],
                            },
                        ],
                    },
                    {
                        "name": "Human-in-the-Loop",
                        "description": "Interrupts, approvals, resume, and PostgreSQL checkpointers.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Design a LangGraph workflow that pauses for manager approval before executing a refund and resumes safely across server restarts.",
                                "short_answer": "Use a durable PostgreSQL checkpointer keyed by thread_id, call interrupt() before the refund node, store the pending request, and resume with Command(resume=decision).",
                                "detailed_answer": "Persist every super-step to Postgres using AsyncPostgresSaver. When the refund exceeds the auto-approve threshold, call interrupt() with structured approval details. A separate API request resumes the exact checkpoint using thread_id, and the refund node stays idempotent via a payment idempotency key.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.SYSTEM_DESIGN,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 10,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["langgraph", "agents", "system-design"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Multi-Agent Workflows",
                "description": "Supervisor routing, reflection loops, and cycle safeguards.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Supervisor & Subgraphs",
                        "description": "Delegating tasks to specialist sub-agents with isolated state.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "How do you prevent infinite loops in a multi-agent LangGraph supervisor workflow?",
                                "short_answer": "Set recursion_limit, track explicit retry/step counters in state, enforce structured routing enums, and add a fallback node to gracefully terminate.",
                                "detailed_answer": "Cyclic graphs can stall if agents bounce tasks endlessly. Always configure recursion_limit on invoke/stream, increment a per-route counter in state, validate supervisor decisions against allowed next-node enums, and route to a summarization/escalation node when max steps are reached.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 7,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["langgraph", "agents", "debugging"],
                            },
                        ],
                    },
                    {
                        "name": "Reflection Loops",
                        "description": "Generate-critique-revise patterns for higher quality outputs.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Implement a conditional edge in LangGraph that loops back to refine an answer until quality >= 0.8 or max 3 attempts.",
                                "short_answer": "Return the next node name ('revise' or END) from a router function inspecting state['score'] and state['attempts'].",
                                "detailed_answer": "Conditional edges keep loop control explicit and testable in Python rather than hidden inside prompts. Always include an upper bound on attempts so latency and token spend remain predictable.",
                                "practical_example": "def route(state):\n    if state['score'] >= 0.8 or state['attempts'] >= 3:\n        return 'end'\n    return 'revise'",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.CODING,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["langgraph", "python", "agents"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    # --------------------------------------------------------
    # Python Frameworks
    # --------------------------------------------------------
    {
        "name": "FastAPI",
        "slug": "fastapi",
        "description": "High-performance async Python web framework with Pydantic v2 and OpenAPI.",
        "icon": "code",
        "colour": "teal",
        "display_order": 7,
        "categories": [
            {
                "name": "API Design & Validation",
                "description": "Pydantic models, dependency injection, routing, and OpenAPI schemas.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Dependency Injection",
                        "description": "Depends(), yield dependencies, database sessions, and overrides.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "How does FastAPI dependency injection work with yield for database session cleanup?",
                                "short_answer": "Code before yield runs before the endpoint (setup), the yielded value is injected, and code in finally after yield always runs after the response is sent (cleanup).",
                                "detailed_answer": "A generator dependency like get_db() creates a SQLAlchemy session, yields it to the path operation, and closes it in a finally block even if the endpoint raises an exception. Dependencies are cached per request by default and can be overridden cleanly in tests via app.dependency_overrides.",
                                "practical_example": "def get_db():\n    db = SessionLocal()\n    try:\n        yield db\n    finally:\n        db.close()",
                                "real_world_use_case": "Managing DB sessions, auth context, rate limiters, and tenant scoping consistently across FastAPI routers.",
                                "common_mistakes": "Forgetting try/finally around yield, causing leaked DB connections when exceptions occur.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["fastapi", "python", "sql"],
                            },
                        ],
                    },
                    {
                        "name": "Pydantic v2 Validation",
                        "description": "BaseModel schemas, field validators, response models, and serialization.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Why should you define separate request and response Pydantic schemas in FastAPI?",
                                "short_answer": "To avoid leaking sensitive fields (like password_hash), decouple API contracts from DB models, and enforce strict input/output validation.",
                                "detailed_answer": "Using SQLAlchemy models directly as responses risks accidental field exposure and lazy-load errors. Separate Create/Update/Response schemas let you validate only writable fields on input, serialize computed fields cleanly on output, and generate accurate OpenAPI docs.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["fastapi", "python"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "Async, Middleware & Security",
                "description": "Event loop safety, background tasks, CORS, and JWT authentication.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Sync vs Async Endpoints",
                        "description": "Threadpool execution for def routes vs event loop for async def.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "What happens if you call a blocking SQLAlchemy query inside an async def FastAPI endpoint?",
                                "short_answer": "It blocks the entire event loop, stalling concurrent requests until the query finishes. Use regular def (runs in a worker threadpool) or true async SQLAlchemy.",
                                "detailed_answer": "FastAPI runs plain def path operations in Starlette's threadpool automatically, isolating blocking I/O. An async def route runs directly on the main event loop thread—any synchronous blocking call (requests, time.sleep, sync DB driver) degrades concurrency and spikes tail latency across all users.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.DEBUGGING,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["fastapi", "python", "concurrency", "performance"],
                            },
                        ],
                    },
                    {
                        "name": "Background Tasks & Lifespan",
                        "description": "BackgroundTasks, lifespan events, and graceful shutdown.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "When should you use FastAPI BackgroundTasks vs a durable queue like Celery or Redis Queue?",
                                "short_answer": "Use BackgroundTasks for lightweight, non-critical post-response work (metrics, small emails). Use Celery/RQ/Kafka for heavy, retriable, or crash-safe jobs.",
                                "detailed_answer": "BackgroundTasks execute in the same web server process after the HTTP response is sent. If the container restarts or crashes, in-flight tasks are lost, and CPU-heavy tasks steal resources from API traffic. Durable queues provide retries, dead-letter queues, horizontal scaling, and persistence.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["fastapi", "system-design"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Django",
        "slug": "django",
        "description": "Batteries-included Python web framework, Django ORM, and Django REST Framework.",
        "icon": "layers",
        "colour": "emerald",
        "display_order": 8,
        "categories": [
            {
                "name": "Django ORM & Migrations",
                "description": "QuerySets, select_related, prefetch_related, transactions, and migrations.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Query Optimization",
                        "description": "select_related vs prefetch_related, indexes, and F/Q expressions.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Explain the difference between select_related() and prefetch_related() in Django ORM.",
                                "short_answer": "select_related() uses SQL JOINs for single-valued relationships (ForeignKey/OneToOne). prefetch_related() runs a separate query with IN (...) and joins in Python for multi-valued relationships (ManyToMany/reverse FK).",
                                "detailed_answer": "Both prevent N+1 queries. Use select_related() when traversing forward ForeignKey or OneToOne links so everything returns in one SQL query. Use prefetch_related() (optionally with Prefetch objects) for reverse ForeignKeys and ManyToMany collections to avoid huge cartesian row multiplication from JOINs.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["django", "python", "sql", "performance"],
                            },
                        ],
                    },
                    {
                        "name": "Zero-Downtime Migrations",
                        "description": "Safe schema changes on large production PostgreSQL tables.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How do you safely rename or drop a column in Django with zero downtime?",
                                "short_answer": "Use the expand-and-contract pattern across multiple deploys: add the new column, dual-write & backfill, switch reads, stop writing old column, then drop it.",
                                "detailed_answer": "Renaming a column in one migration breaks running app instances that still query the old name. In production, add the nullable new column first, update code to write both and backfill old rows in batches, switch reads to the new column, remove references in code, and only drop the old column in a subsequent deploy.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 8,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["django", "sql", "system-design"],
                            },
                        ],
                    },
                ],
            },
            {
                "name": "DRF & Architecture",
                "description": "Serializers, ViewSets, permissions, middleware, and signals.",
                "display_order": 2,
                "topics": [
                    {
                        "name": "Middleware & Signals",
                        "description": "Request/response pipeline and when to avoid signals.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "What are the pitfalls of overusing Django signals for core business logic?",
                                "short_answer": "Signals create hidden control flow, make debugging/testing harder, can silently trigger outside transactions, and don't run on bulk_create()/update().",
                                "detailed_answer": "Prefer explicit service-layer functions called directly from views/tasks for core workflows. Reserve signals for loosely coupled side effects, and use transaction.on_commit() when triggering emails or Celery tasks so they only run if the DB commit succeeds.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["django", "python"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Flask",
        "slug": "flask",
        "description": "Lightweight WSGI Python framework with Blueprints and flexible extensions.",
        "icon": "code",
        "colour": "amber",
        "display_order": 9,
        "categories": [
            {
                "name": "Core Architecture",
                "description": "App factory pattern, Blueprints, application and request contexts.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "App Factory & Blueprints",
                        "description": "Structuring modular Flask apps for testing and multiple configs.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Why use the application factory pattern (create_app) and Blueprints in Flask?",
                                "short_answer": "create_app() lets you instantiate multiple isolated apps with different configs (e.g., testing vs production) and avoids circular imports; Blueprints organize routes modularly.",
                                "detailed_answer": "Instead of creating a global app = Flask(__name__) at module import time, create_app(config) initializes extensions with init_app(app) and registers Blueprints. This enables clean pytest fixtures, separate staging/prod settings, and scalable feature-based directory structure.",
                                "practical_example": "def create_app(config_name='default'):\n    app = Flask(__name__)\n    app.config.from_object(config[config_name])\n    db.init_app(app)\n    app.register_blueprint(api_bp, url_prefix='/api')\n    return app",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["flask", "python"],
                            },
                        ],
                    },
                    {
                        "name": "Request & App Contexts",
                        "description": "Context locals (g, current_app, request) and teardown hooks.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "What is the difference between Flask's application context and request context?",
                                "short_answer": "Application context holds app-level state (current_app, g) usable in CLI scripts/tasks; request context holds per-HTTP-request state (request, session) and pushes an app context if needed.",
                                "detailed_answer": "Flask uses ContextVar-backed proxies so code can access current_app, g, request, and session cleanly without passing them through every function. CLI commands or Celery tasks push app.app_context() without needing a fake HTTP request.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["flask", "python"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    # --------------------------------------------------------
    # AI / ML / Agent Frameworks
    # --------------------------------------------------------
    {
        "name": "PyTorch",
        "slug": "pytorch",
        "description": "Deep learning framework covering tensors, autograd, training, and GPU optimization.",
        "icon": "brain",
        "colour": "rose",
        "display_order": 10,
        "categories": [
            {
                "name": "Tensors, Autograd & Training",
                "description": "Dynamic graphs, training loops, mixed precision, and debugging.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Autograd & Gradient Flow",
                        "description": "zero_grad(), backward(), detach(), and inference_mode().",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Why must you call optimizer.zero_grad() before loss.backward() in a PyTorch training loop?",
                                "short_answer": "PyTorch accumulates gradients by default (.grad += new_grad) instead of overwriting them, so omitting zero_grad() sums gradients across batches.",
                                "detailed_answer": "Accumulation is useful intentionally for gradient accumulation (simulating larger batch sizes across micro-batches), RNNs, or multi-loss training. For standard mini-batch SGD/Adam, call optimizer.zero_grad(set_to_none=True) each step to clear old gradients and slightly reduce memory overhead.",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["pytorch", "ai"],
                            },
                            {
                                "question": "Write a minimal PyTorch evaluation step using torch.inference_mode() and explain how it differs from model.eval().",
                                "short_answer": "model.eval() changes layer behavior (Dropout/BatchNorm), while torch.inference_mode() disables autograd tracking and view overhead to save memory and speed up inference.",
                                "detailed_answer": "Developers often assume model.eval() turns off gradient computation—it does not! Always pair model.eval() with torch.inference_mode() (or torch.no_grad()) during validation and production serving.",
                                "practical_example": "model.eval()\nwith torch.inference_mode():\n    logits = model(inputs)",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.CODING,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["pytorch", "ai", "performance"],
                            },
                        ],
                    },
                    {
                        "name": "Mixed Precision & DDP",
                        "description": "torch.amp, BF16/FP16, and DistributedDataParallel.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How does BF16 mixed-precision training differ from FP16 in PyTorch?",
                                "short_answer": "BF16 shares FP32's exponent range so it rarely overflows/underflows and usually needs no GradScaler, whereas FP16 has a narrower range requiring dynamic loss scaling.",
                                "detailed_answer": "FP16 offers slightly higher mantissa precision (10 bits vs 7 bits) but a much smaller dynamic range (max ~65504), causing NaN gradients without GradScaler. On Ampere+ GPUs (A100, H100), torch.autocast(device_type='cuda', dtype=torch.bfloat16) offers much greater training stability.",
                                "difficulty": DifficultyLevel.ADVANCED,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Senior",
                                "estimated_reading_minutes": 7,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["pytorch", "ai", "performance"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Hugging Face",
        "slug": "huggingface",
        "description": "Transformers, Tokenizers, Datasets, PEFT/LoRA, and model serving.",
        "icon": "sparkles",
        "colour": "violet",
        "display_order": 11,
        "categories": [
            {
                "name": "Transformers & Fine-Tuning",
                "description": "AutoModel, tokenization, LoRA/QLoRA adapters, and quantization.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "LoRA & QLoRA (PEFT)",
                        "description": "Low-rank adapters, 4-bit NF4 quantization, and VRAM savings.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "How does QLoRA let you fine-tune a large LLM on a single consumer GPU?",
                                "short_answer": "It freezes base weights in 4-bit NF4 quantization (with double quantization), trains small low-rank BF16/FP16 LoRA adapters, and uses paged optimizers to avoid OOM spikes.",
                                "detailed_answer": "Full fine-tuning requires VRAM for weights, gradients, and Adam optimizer states (often 4–6× weight memory). QLoRA compresses the frozen base model to 4 bits via bitsandbytes and only stores optimizer states for ~1% trainable LoRA parameters, cutting memory dramatically with near-full-finetune quality.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 7,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["huggingface", "llm", "genai"],
                            },
                        ],
                    },
                    {
                        "name": "Tokenizers & Padding",
                        "description": "BPE/SentencePiece, attention masks, and left vs right padding.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "Why must you use left-padding instead of right-padding for batched autoregressive text generation?",
                                "short_answer": "Decoder-only models generate the next token from the final position in the sequence; right-padding places pad tokens at the end and corrupts generation alignment.",
                                "detailed_answer": "During training, right-padding works fine with an attention mask. During batched generation (model.generate), every prompt must end at the same rightmost index so the model predicts the first generated token for all rows in parallel—therefore set tokenizer.padding_side = 'left' and ensure pad_token_id is configured.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.DEBUGGING,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["huggingface", "llm", "debugging"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "LlamaIndex",
        "slug": "llamaindex",
        "description": "Data framework for LLM applications, indexing, RAG pipelines, and Workflows.",
        "icon": "database",
        "colour": "blue",
        "display_order": 12,
        "categories": [
            {
                "name": "Indexing & Retrieval",
                "description": "Ingestion pipelines, node parsers, indexes, and query engines.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Node Parsers & Indexes",
                        "description": "Hierarchical chunks, metadata extractors, and VectorStoreIndex.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "Explain the difference between Retriever, Postprocessor, and Response Synthesizer in LlamaIndex.",
                                "short_answer": "Retriever fetches candidate nodes from the index, Postprocessor filters/reranks/transforms those nodes, and Response Synthesizer builds the final LLM answer from the selected context.",
                                "detailed_answer": "This modular pipeline makes RAG debugging straightforward: evaluate retrieval recall before blaming the LLM, plug in SentenceTransformerRerank or metadata filters as postprocessors, and swap synthesis modes (compact, refine, tree_summarize) based on context size and latency goals.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["llamaindex", "rag", "llm"],
                            },
                        ],
                    },
                    {
                        "name": "Incremental Ingestion",
                        "description": "Docstore hashing, deduplication, and updating changed documents.",
                        "display_order": 2,
                        "questions": [
                            {
                                "question": "How do you avoid re-embedding unchanged documents during scheduled LlamaIndex ingestion runs?",
                                "short_answer": "Attach a persistent docstore with docstore_strategy='upserts' so LlamaIndex hashes document content and skips unchanged records while updating modified ones.",
                                "detailed_answer": "Embedding entire corpora daily wastes API cost and vector DB writes. Use IngestionPipeline with a Redis/Postgres-backed docstore and content hash comparison, handling deletions explicitly when source documents disappear.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.SCENARIO_BASED,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 6,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": False,
                                "tags": ["llamaindex", "rag", "performance"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "CrewAI",
        "slug": "crewai",
        "description": "Multi-agent orchestration framework with Agents, Tasks, Crews, and Flows.",
        "icon": "git-branch",
        "colour": "orange",
        "display_order": 13,
        "categories": [
            {
                "name": "Multi-Agent Orchestration",
                "description": "Sequential vs hierarchical crews, Flows, tools, and guardrails.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Crews vs Flows",
                        "description": "Balancing autonomous delegation with deterministic control.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "When should you combine CrewAI Flows with Crews instead of using a single autonomous Crew?",
                                "short_answer": "Use Flows for deterministic branching, state management, retries, and API orchestration; embed focused Crews inside Flow steps where autonomous agent reasoning adds value.",
                                "detailed_answer": "Purely autonomous multi-agent crews can be slow, expensive, and unpredictable in production. Flows give you explicit Python routing (@start, @listen, @router) and typed state while delegating bounded tasks (research, drafting, critique) to specialized Crews with Pydantic output schemas.",
                                "difficulty": DifficultyLevel.INTERMEDIATE,
                                "question_type": QuestionType.SYSTEM_DESIGN,
                                "experience_level": "Mid-level",
                                "estimated_reading_minutes": 7,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["crewai", "agents", "system-design"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Scikit-learn",
        "slug": "scikit-learn",
        "description": "Classical ML framework for preprocessing, pipelines, cross-validation, and modeling.",
        "icon": "brain",
        "colour": "green",
        "display_order": 14,
        "categories": [
            {
                "name": "Pipelines & Validation",
                "description": "Data leakage prevention, ColumnTransformer, and hyperparameter tuning.",
                "display_order": 1,
                "topics": [
                    {
                        "name": "Leakage-Free Pipelines",
                        "description": "Fitting scalers, encoders, and models strictly inside CV folds.",
                        "display_order": 1,
                        "questions": [
                            {
                                "question": "How do Pipeline and ColumnTransformer prevent data leakage during cross-validation?",
                                "short_answer": "They refit imputers, scalers, and encoders separately on each training fold and only call .transform() on the validation fold, preventing validation statistics from leaking into training.",
                                "detailed_answer": "Calling StandardScaler().fit_transform(X) on the full dataset before train_test_split or GridSearchCV leaks validation mean/variance into training and inflates CV scores. Wrapping preprocessing and estimators in a sklearn Pipeline guarantees strict fold isolation and simplifies production serialization.",
                                "practical_example": "pipe = Pipeline([\n    ('prep', ColumnTransformer([('num', StandardScaler(), num_cols)])),\n    ('clf', LogisticRegression(class_weight='balanced')),\n])\nscores = cross_val_score(pipe, X_train, y_train, cv=5, scoring='roc_auc')",
                                "difficulty": DifficultyLevel.BEGINNER,
                                "question_type": QuestionType.THEORETICAL,
                                "experience_level": "Junior",
                                "estimated_reading_minutes": 5,
                                "status": QuestionStatus.PUBLISHED,
                                "is_frequently_asked": True,
                                "tags": ["scikit-learn", "python", "ai", "evaluation"],
                            },
                        ],
                    },
                ],
            },
        ],
    },
]


# --------------------------------------------------------
# Default user seed (auto-created on startup)
# --------------------------------------------------------

DEFAULT_ADMIN_EMAIL = "admin@example.com"
DEFAULT_ADMIN_PASSWORD = "Admin123!"
DEFAULT_LEARNER_EMAIL = "learner@example.com"
DEFAULT_LEARNER_PASSWORD = "Learner123!"


def seed_default_users(db) -> None:
    """Create default admin and learner users if they don't already exist.

    Reads SEED_ADMIN_EMAIL / SEED_ADMIN_PASSWORD and SEED_LEARNER_EMAIL /
    SEED_LEARNER_PASSWORD from .env / environment. In non-production
    environments, falls back to local demo defaults.
    """
    admin_email = settings.SEED_ADMIN_EMAIL or (None if settings.is_production else DEFAULT_ADMIN_EMAIL)
    admin_password = settings.SEED_ADMIN_PASSWORD or (None if settings.is_production else DEFAULT_ADMIN_PASSWORD)
    learner_email = settings.SEED_LEARNER_EMAIL or (None if settings.is_production else DEFAULT_LEARNER_EMAIL)
    learner_password = settings.SEED_LEARNER_PASSWORD or (None if settings.is_production else DEFAULT_LEARNER_PASSWORD)

    if admin_email and admin_password:
        admin_email_norm = admin_email.lower()
        admin_user = db.execute(
            select(User).where(User.email == admin_email_norm)
        ).scalar_one_or_none()
        if not admin_user:
            admin_user = User(
                username="admin",
                email=admin_email_norm,
                password_hash=hash_password(admin_password),
                full_name="System Administrator",
                role=UserRole.ADMIN,
                is_active=True,
            )
            db.add(admin_user)
            db.flush()
            print(f"Created default admin user: {admin_email_norm}")
    elif settings.is_production:
        print("WARNING: SEED_ADMIN_EMAIL / SEED_ADMIN_PASSWORD not set; skipping admin user seed.")

    if learner_email and learner_password:
        learner_email_norm = learner_email.lower()
        learner_user = db.execute(
            select(User).where(User.email == learner_email_norm)
        ).scalar_one_or_none()
        if not learner_user:
            learner_user = User(
                username="learner",
                email=learner_email_norm,
                password_hash=hash_password(learner_password),
                full_name="Demo Learner",
                role=UserRole.LEARNER,
                is_active=True,
            )
            db.add(learner_user)
            db.flush()
            print(f"Created default learner user: {learner_email_norm}")
    elif settings.is_production:
        print("WARNING: SEED_LEARNER_EMAIL / SEED_LEARNER_PASSWORD not set; skipping learner user seed.")

    db.commit()


def seed() -> None:
    create_tables()
    db = SessionLocal()
    try:
        # Create default admin + learner users first
        seed_default_users(db)

        user = db.execute(select(User).order_by(User.created_at)).scalars().first()
        user_id = user.id if user else None

        # Tags
        tag_map = {}
        tag_names = [
            "python", "concurrency", "performance", "debugging", "sql",
            "ai", "evaluation", "llm", "genai", "rag", "embeddings",
            "langchain", "langgraph", "agents", "system-design",
            "fastapi", "django", "flask", "pytorch", "huggingface",
            "llamaindex", "crewai", "scikit-learn",
        ]
        for name in tag_names:
            tag = db.execute(select(Tag).where(Tag.slug == name)).scalar_one_or_none()
            if not tag:
                tag = Tag(name=name.replace("-", " ").title(), slug=name, owner_id=None, is_active=True)
                db.add(tag)
                db.flush()
            tag_map[name] = tag

        created_questions = []
        created_techs = []

        for t_data in SEED_TREE:
            tech = db.execute(select(Technology).where(Technology.slug == t_data["slug"])).scalar_one_or_none()
            if not tech:
                tech = Technology(
                    name=t_data["name"],
                    slug=t_data["slug"],
                    description=t_data["description"],
                    icon=t_data["icon"],
                    colour=t_data["colour"],
                    display_order=t_data["display_order"],
                    visibility=TechnologyVisibility.GLOBAL,
                    is_active=True,
                )
                db.add(tech)
                db.flush()
            created_techs.append(tech)

            for c_data in t_data["categories"]:
                cat = db.execute(
                    select(Category).where(
                        Category.name == c_data["name"],
                        Category.technology_id == tech.id,
                    )
                ).scalar_one_or_none()
                if not cat:
                    cat = Category(
                        name=c_data["name"],
                        description=c_data["description"],
                        display_order=c_data["display_order"],
                        technology_id=tech.id,
                        visibility=CategoryVisibility.GLOBAL,
                        is_active=True,
                    )
                    db.add(cat)
                    db.flush()

                for tp_data in c_data["topics"]:
                    topic = db.execute(
                        select(Topic).where(
                            Topic.name == tp_data["name"],
                            Topic.category_id == cat.id,
                        )
                    ).scalar_one_or_none()
                    if not topic:
                        topic = Topic(
                            name=tp_data["name"],
                            description=tp_data["description"],
                            display_order=tp_data["display_order"],
                            category_id=cat.id,
                            is_active=True,
                        )
                        db.add(topic)
                        db.flush()

                    for idx, q_data in enumerate(tp_data["questions"], start=1):
                        q = db.execute(
                            select(Question).where(
                                Question.question == q_data["question"],
                                Question.topic_id == topic.id,
                            )
                        ).scalar_one_or_none()
                        if not q:
                            q = Question(
                                topic_id=topic.id,
                                question=q_data["question"],
                                short_answer=q_data.get("short_answer"),
                                detailed_answer=q_data.get("detailed_answer"),
                                practical_example=q_data.get("practical_example"),
                                real_world_use_case=q_data.get("real_world_use_case"),
                                common_mistakes=q_data.get("common_mistakes"),
                                difficulty=q_data["difficulty"],
                                question_type=q_data["question_type"],
                                experience_level=q_data.get("experience_level"),
                                estimated_reading_minutes=q_data.get("estimated_reading_minutes", 5),
                                status=q_data.get("status", QuestionStatus.PUBLISHED),
                                is_frequently_asked=q_data.get("is_frequently_asked", False),
                                visibility="global",
                                created_by=user_id,
                                display_order=idx,
                                is_active=True,
                            )
                            db.add(q)
                            db.flush()

                            # Question tags
                            for t_idx, tag_slug in enumerate(q_data.get("tags", []), start=1):
                                tag_obj = tag_map.get(tag_slug)
                                if tag_obj:
                                    db.add(QuestionTag(question_id=q.id, tag_id=tag_obj.id, display_order=t_idx))

                            # Code example
                            ce = q_data.get("code_example")
                            if ce:
                                db.add(
                                    QuestionCodeExample(
                                        question_id=q.id,
                                        language=ce["language"],
                                        title=ce["title"],
                                        source_code=ce["source_code"],
                                        expected_output=ce.get("expected_output"),
                                        explanation=ce.get("explanation"),
                                        display_order=1,
                                    )
                                )

                            # Follow-up
                            fu = q_data.get("followup")
                            if fu:
                                db.add(
                                    QuestionFollowup(
                                        question_id=q.id,
                                        followup_question=fu["followup_question"],
                                        followup_answer=fu.get("followup_answer"),
                                        display_order=1,
                                    )
                                )

                            # Reference
                            ref = q_data.get("reference")
                            if ref:
                                db.add(
                                    QuestionReference(
                                        question_id=q.id,
                                        title=ref["title"],
                                        source_url=ref["source_url"],
                                    )
                                )

                            # MCQ Options
                            for o_idx, (text_val, is_corr, expl) in enumerate(q_data.get("options", []), start=1):
                                db.add(
                                    QuestionOption(
                                        question_id=q.id,
                                        option_text=text_val,
                                        is_correct=is_corr,
                                        explanation=expl,
                                        display_order=o_idx,
                                    )
                                )

                        created_questions.append(q)

        # Sample user-scoped records (bookmarks, notes, progress, practice session, audit log)
        if user_id and created_questions:
            now = datetime.now(timezone.utc)
            first_q = created_questions[0]
            second_q = created_questions[1] if len(created_questions) > 1 else first_q

            if not db.execute(select(Bookmark).where(Bookmark.user_id == user_id, Bookmark.question_id == first_q.id)).scalar_one_or_none():
                db.add(Bookmark(user_id=user_id, question_id=first_q.id))

            if not db.execute(select(UserNote).where(UserNote.user_id == user_id, UserNote.question_id == first_q.id)).scalar_one_or_none():
                db.add(UserNote(user_id=user_id, question_id=first_q.id, note="Remember to contrast asyncio with multiprocessing for CPU-bound tasks."))

            if not db.execute(select(QuestionProgress).where(QuestionProgress.user_id == user_id, QuestionProgress.question_id == first_q.id)).scalar_one_or_none():
                db.add(
                    QuestionProgress(
                        user_id=user_id,
                        question_id=first_q.id,
                        status=QuestionProgressStatus.COMPLETED,
                        confidence_level=4,
                        revision_count=2,
                        last_reviewed_at=now,
                        next_review_at=now + timedelta(days=14),
                        completed_at=now,
                    )
                )

            existing_session = db.execute(select(PracticeSession).where(PracticeSession.user_id == user_id)).scalars().first()
            if not existing_session and created_techs:
                ps = PracticeSession(
                    user_id=user_id,
                    technology_id=created_techs[0].id,
                    session_type=PracticeSessionType.REVISE,
                    total_questions=2,
                    completed_at=now,
                    score=100,
                    status=PracticeSessionStatus.COMPLETED,
                )
                db.add(ps)
                db.flush()
                db.add(
                    PracticeAnswer(
                        session_id=ps.id,
                        question_id=first_q.id,
                        submitted_answer="Use asyncio for I/O concurrency and multiprocessing for CPU-bound work.",
                        self_rating=5,
                        is_correct=True,
                        feedback="Clear and accurate trade-off explanation.",
                    )
                )
                db.add(
                    PracticeAnswer(
                        session_id=ps.id,
                        question_id=second_q.id,
                        submitted_answer="Bound concurrency with asyncio.Semaphore and TaskGroup.",
                        self_rating=4,
                        is_correct=True,
                        feedback="Solid debugging strategy.",
                    )
                )

            if not db.execute(select(AuditLog).where(AuditLog.action == "SEED_INITIALIZED")).scalar_one_or_none():
                db.add(
                    AuditLog(
                        user_id=user_id,
                        action="SEED_INITIALIZED",
                        entity_type="database",
                        safe_metadata=json.dumps({"technologies": len(created_techs), "questions": len(created_questions)}),
                    )
                )

        db.commit()
        print("Seed completed successfully!")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
