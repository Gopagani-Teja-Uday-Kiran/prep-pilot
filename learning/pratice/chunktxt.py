import json
from pathlib import Path

file_path = Path("textspirit.txt")
DATA_DIR = Path("rag_data")

CHUNKS_PATH = DATA_DIR / "scrape.jsonl"

DATA_DIR.mkdir(parents=True, exist_ok=True)

text=file_path.read_text(encoding="utf-8")
if not text.strip():
    raise ValueError("The TXT file is empty.")

def create_chunks(text,chunk_size=70,overlap=2):
    if chunk_size<=0 or overlap <0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap values.")
    chunks=[]
    start=0
    while start<len(text):
        end=start+chunk_size
        chunk=text[start:end]
        chunks.append(chunk)
        start+=chunk_size-overlap
    return chunks
chunks=create_chunks(text,chunk_size=70,overlap=2)

with CHUNKS_PATH.open("w",encoding="utf-8") as f:
    for index,chunk in enumerate(chunks):
        record={
            "chunkid":f"python_chunk_{index}",
            "chunkindex":index,
            "source":file_path.name,
            "text":chunk
        }
        f.write(json.dumps(record,ensure_ascii=False)+"\n")
print(f"Chunks created and saved to {CHUNKS_PATH.resolve()}. Total chunks: {len(chunks)}")