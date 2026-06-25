# # maim.py

# import logging
# from fastapi import FastAPI
# import inngest
# import inngest.fast_api
# from inngest.experimental import ai
# from dotenv import load_dotenv
# import uuid
# import os
# import datetime
# from data_loader import load_and_chunk_pdf, embed_texts
# from vector_db import QdrantStorage
# from custom_types import RAQQueryResult, RAGSearchResult, RAGUpsertResult, RAGChunkAndSrc

# load_dotenv()


# inngest_client = inngest.Inngest(
#     app_id="rag_app",
#     logger=logging.getLogger("uvicorn"),
#     is_production=False,
#     serializer=inngest.PydanticSerializer()
# )

# @inngest_client.create_function(
#     fn_id="RAG: Ingest PDF",
#     trigger=inngest.TriggerEvent(event="rag/ingest_pdf")
# )
# async def rag_inngest_pdf(ctx: inngest.Context):
#     #  return {"hello": "world"}
#     def _load(ctx: inngest.Context) -> RAGChunkAndSrc:
#         pdf_path =  ctx.event.data["pdf_path"]
#         source_id = ctx.event.data.get("source_id", pdf_path)
#         chunks = load_and_chunk_pdf(pdf_path)
#         return RAGChunkAndSrc(chunks=chunks, source_id=source_id)
    
    
#     def _upsert(chunks_and_src: RAGChunkAndSrc) -> RAGUpsertResult:
#         chunks = chunks_and_src.chunks
#         source_id = chunks_and_src.source_id
#         vecs = embed_texts(chunks)
#         ids = [str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source_id}:{i}")) for i in range(len(chunks))]
#         payloads = [{"source": source_id, "text": chunks[i]} for i in range(len(chunks))]
#         QdrantStorage().upsert(ids, vecs, payloads)
#         return RAGUpsertResult(ingested=len(chunks))
    
#     chunks_and_src = await ctx.step.run("load-and-chunk", lambda: _load(ctx), output_type=RAGChunkAndSrc)
#     ingested = await ctx.step.run("embed-and-upsert", lambda: _upsert(chunks_and_src), output_type=RAGUpsertResult)
#     return ingested.model_dump()
 
 
# @inngest_client.create_function(
#     fn_id="RAG: Query PDF",
#     trigger=inngest.TriggerEvent(event="rag/query_pdf_ai")
# )
# async def rag_query_pdf_ai(ctx: inngest.Context):
#     def _search(question: str, top_k: int = 5):
#         query_vec = embed_texts([question])[0]
#         store = QdrantStorage()
#         found = store.search(query_vec, top_k)
#         return RAGSearchResult(contexts=found["contexts"], sources=found["sources"])
    
#     question = ctx.event.data["question"]
#     top_k = int(ctx.event.data.get("top_k", 5))
    
#     found = await ctx.step.run("embed-and-search", lambda: _search(question, top_k), output_type=RAGSearchResult)
    
#     content_block = "\n\n".join(f"- {c}" for c in found.contexts)
#     user_content = (
#         "Use the following context to answer the question.\n\n"
#         f"Context:\n{content_block}\n\n"
#         f"Question: {question}\n\n"
#         "Answer concisely using the context above."
#     )
    
#     adapter = ai.openai.Adapter(
#         auth_key=os.getenv("OPENAI_API_KEY"),
#         model="gpt-4o-mini"
#     )
    
#     res = await ctx.step.ai.infer(
#         "llm-answer",
#         adapter=adapter,
#         body={
#             "max_tokens":1024,
#             "temperature": 0.2,
#             "messages":[
#                 {"role": "system", "content": "you answer questions using only the provided context."},
#                 {"role": "user", "content": user_content}
            
#             ]
#         }
#     )
    
#     answer = res["choices"][0]["message"]["content"].strip()
#     return {"answe": answer, "sources": found.sources, "num_contexts": len(found.contexts)}



# app = FastAPI()

# inngest.fast_api.serve(app, inngest_client, [rag_inngest_pdf, rag_query_pdf_ai])







# # custom_types.py

# # import pydantic


# # class RAGChunkAndSrc(pydantic.BaseModel):
# #     chunks: list[str]
# #     source_id: str = None
    
    
# # class RAGUpsertResult(pydantic.BaseModel):
# #     ingested: int
    

# # class RAGSearchResult(pydantic.BaseModel):
# #     contexts: list[str]
# #     sources: list[str]
    

# # class RAQQueryResult(pydantic.BaseModel):
# #     answer: str
# #     sources: list[str]
# #     num_contexts: int



# vector_db.py


# from qdrant_client import QdrantClient
# from qdrant_client.models import VectorParams, Distance, PointStruct

# class QdrantStorage: 
#     def __init__(self, url="http://localhost:6333", collection="docs", dim=3072):
#         self.client = QdrantClient(url=url, timeout=30)
#         self.collection = collection
#         if not self.client.collection_exists(self.collection):
#             self.client.create_collection(
#                 collection_name=self.collection,
#                 vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
#                 )
            
#     def upsert(self, ids, vectors, payloads):
#         points = [PointStruct(id=ids[i], vector=vectors[i], payload=payloads[i]) for i in range(len(ids))]
#         self.client.upsert(self.collection, points=points)
        
        
#     def search(self, query_vector, top_k: int=5):
#         results = self.client.search(
#             collection_name=self.collection,
#             query_vector=query_vector,
#             with_payload=True,
#             limit=top_k
#         )
        
#         contexts = []
#         sources = set()
        
#         for r in results:
#             payload = getattr(r, "payload", None) or {}
#             text = payload.get("text", "")
#             source = payload.get("source", "")
#             if text:
#                 contexts.append(text)
#                 sources.add(source)
                
#         return {"contexts":contexts, "sources": list(sources)}
    
    
    
    
# data_loader.py
    
    
#     from openai import OpenAI
# from llama_index.readers.file import PDFReader
# from llama_index.core.node_parser import SentenceSplitter
# from dotenv import load_dotenv

# load_dotenv()

# client = OpenAI()
# EMBED_MODEL = "text-embedding-3-large"
# EMBED_DIM = 3072


# splitter = SentenceSplitter(chunk_size=1000, chunk_overlap=200)

# def load_and_chunk_pdf(path: str):
#     docs = PDFReader().load_data(file=path)
#     texts = [d.text for d in  docs if getattr(d, "text", None)]
#     chunks = []
#     for t in texts:
#         chunks.extend(splitter.split_text(t))
#     return chunks

# def embed_texts(texts:list[str])-> list[list[float]]:
#     response = client.embeddings.create(
#         model=EMBED_MODEL,
#         input=texts,
        
#     )
#     return [item.embedding for item in response.data]