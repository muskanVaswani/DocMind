# DocMind - Intelligent Document Question Answering System

## Overview

DocMind is a Retrieval-Augmented Generation (RAG) application that enables users to interact with PDF and text documents using natural language. Instead of manually searching through lengthy documents, users can upload their files and ask questions in plain English. The system retrieves the most relevant document sections using semantic search and generates context-aware answers using a Large Language Model.

The project demonstrates the complete RAG pipeline including document ingestion, text processing, vector embedding generation, semantic retrieval, and response generation.

---

## Features

* Upload PDF and text documents
* Automatic document parsing and preprocessing
* Intelligent text chunking for efficient retrieval
* Semantic search using vector embeddings
* Context-aware answer generation
* Retrieval-Augmented Generation (RAG) pipeline
* Interactive web interface built with Streamlit
* Modular architecture for easy extension

---

## Tech Stack

* Python
* LlamaIndex
* Qdrant Vector Database
* OpenAI API
* Streamlit
* Inngest

---

## How It Works

1. Upload a document.
2. Extract text from the document.
3. Split the content into meaningful chunks.
4. Generate vector embeddings for each chunk.
5. Store embeddings in Qdrant.
6. Convert the user's question into an embedding.
7. Retrieve the most relevant document chunks using semantic similarity.
8. Provide the retrieved context to the LLM.
9. Generate an accurate answer grounded in the document.

---

## Project Structure

```
DocMind/
│
├── app/
├── data/
├── embeddings/
├── ingestion/
├── retrieval/
├── prompts/
├── utils/
├── streamlit_app.py
├── requirements.txt
└── README.md
```

---

## Installation

```bash
git clone https://github.com/muskanVaswani/DocMind.git

cd DocMind

pip install -r requirements.txt
```

Create a `.env` file and add your API credentials.

```text
OPENAI_API_KEY=your_api_key
or 
use any opensource platform
```

Run the application.

```bash
streamlit run streamlit_app.py
```

---

## Usage

1. Launch the application.
2. Upload one or more supported documents.
3. Wait for document indexing.
4. Ask questions related to the uploaded content.
5. Receive answers generated from the retrieved document context.

---

## Why Retrieval-Augmented Generation?

Large Language Models have strong reasoning abilities but cannot reliably answer questions about private documents they have never seen.

DocMind combines semantic retrieval with LLM reasoning by first retrieving relevant document passages and then generating answers using only the retrieved context. This improves accuracy, reduces hallucinations, and enables users to query their own knowledge base.

---

## Future Improvements

* Multi-document collections
* Source citations for every answer
* Conversation memory
* Hybrid keyword and semantic search
* OCR support for scanned PDFs
* Support for Word, PowerPoint, and Excel documents
* User authentication
* Deployment using Docker and cloud infrastructure

