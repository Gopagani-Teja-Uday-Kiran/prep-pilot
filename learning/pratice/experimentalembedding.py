import json
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer


path=Path(__file__).resolve().parent
chunks_path=(
    path/"rag_data"/"scrape.jsonl"
)
chromadb_path=path/"rag_data"/"chroma"

MODELNAME="all-MiniLM-L6-v2"
collection_name="textspirit"

records=[]

with chunks_path.open("r",encoding="utf-8") as f:
    for line in f:
        if line.strip():
            records.append(json.loads(line))
if not records:
    raise ValueError(f"No records found in json file ")

documents=[record["text"] for record in records]
ids=[record["chunkid"] for record in records]

metadatas=[{"source":record["source"],
            "chunkindex":record["chunkindex"]
            
            }
            
            for record in records
            
            ]
print("exisiting chunks loaded",len(documents))

model=SentenceTransformer(MODELNAME)
embeddings=model.encode(
    documents,
    show_progress_bar=True,
    normalize_embeddings=True,
)

client=chromadb.PersistentClient(path=chromadb_path)
collection=client.get_or_create_collection(
    name=collection_name,
    metadata={"hnsw:space":"cosine"}
)

batch_size=100
for start in range(0,len(documents),batch_size):
    end=start+batch_size
    collection.upsert(
        documents=documents[start:end],
        metadatas=metadatas[start:end],
        ids=ids[start:end],
        embeddings=embeddings[start:end].tolist()
    ) 
print("Stored in ChromaDB successfully.")
print("Total stored records:", collection.count())

