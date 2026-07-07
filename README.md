# Hiver Open Challenge: AI Suggested-Response & Evaluation System

This repository contains a suggested-response and evaluation system for customer support emails, built for the Hiver Open Challenge.

## Approach & Architecture

The system is split into three main components:
1. **Synthetic Dataset (`generate_dataset.py`)**: A dataset representing typical customer inquiries (billing, inbox syncing, feature requests, agent collision). It contains historical grounding pairs and a set of new test inquiries.
2. **Suggested-Response Generator (`generate_replies.py`)**: A Retrieval-Augmented Generation (RAG) system that retrieves similar historical Q&A pairs to guide response drafting.
3. **Accuracy Evaluator (`evaluate_replies.py`)**: An LLM-as-a-judge evaluation system scoring replies on completeness, tone, and accuracy.

```
[Incoming Email] ──> [RAG Matcher (TF-IDF)] ──> [Few-Shot Prompt] ──> [Gemini API] ──> [Suggested Reply]
                                                                                              │
                                                                                              v
[Evaluation Report] <── [LLM-as-a-Judge Scorecard] <── [Criteria Checklist & Reference] <──────┘
```

---

## Why RAG / Retrieval-Augmented Generation?
For this challenge, we chose a RAG/few-shot retrieval approach over alternative methods like fine-tuning or zero-shot prompting:
* **Why not Fine-Tuning?** Fine-tuning is slow, expensive, and acts as a "black box." It is also difficult to update when policies or pricing plans change.
* **Why RAG?** RAG is highly dynamic. If your support policies or pricing rules change, you simply update the historical database (`history_dataset.json`), and the model immediately adapts without retraining.
* **Our Matcher:** We use a lightweight, zero-dependency token-overlap (Jaccard) similarity algorithm. It is fast, deterministic, and works offline to retrieve the most contextually relevant past ticket.

---

## Why the Accuracy Metric is Right
Standard NLP metrics like **BLEU**, **ROUGE**, or **Cosine Text Similarity** are incorrect for evaluating support emails:
* **The Problem:** They score based on exact word matches or structural similarity. If a generated email is extremely polite but uses different synonyms than the reference response, these metrics give it a very low score.
* **Our Solution (LLM-as-a-Judge):** We use a multi-dimensional scorecard graded by `gemini-2.5-flash` on a scale of 0 to 10 points:
  1. **Completeness (0-5 pts):** Does the suggestion answer all parts of the user's query?
  2. **Tone & Professionalism (0-3 pts):** Is the language polite, helpful, and brand-aligned?
  3. **Accuracy (0-2 pts):** Did it avoid hallucinating information or giving wrong directions?
* **Fact Verification (Checklist):** In addition to scores, the evaluator verifies a boolean checklist of critical facts (e.g., *"mention Lite plan is $15/user/month"*). If the suggestion misses a key detail, the checklist flags it.

---

## How to Run

### 1. Installation
Install the required dependencies:
```bash
pip install -r requirements.txt
```

### 2. Environment Setup
Create a `.env` file in the root directory and add your Gemini API key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 3. Generate the Datasets
Generate the synthetic historical and test data:
```bash
py generate_dataset.py
```

### 4. Run the Response Generator
Draft suggested replies for the incoming test emails:
```bash
py generate_replies.py
```

### 5. Run the Evaluator
Run the accuracy scoring pipeline:
```bash
py evaluate_replies.py
```

Outputs will be saved in `suggested_replies.json` and a detailed quality report will be written to `evaluation_report.json`.

---

## AI Tools Disclosure
This project was developed with the assistance of **Antigravity**, an agentic AI coding assistant from Google DeepMind. Antigravity was used to assist with code structure, RAG implementation, and structuring the evaluation pipeline.
