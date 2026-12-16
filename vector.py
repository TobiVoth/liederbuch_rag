import os
import pandas as pd
from tqdm import tqdm
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1. Konfiguration & Modelle
db_location = "./chrome_vector_store_songs"
embeddings = OllamaEmbeddings(model="mxbai-embed-large")

# Falls der Ordner nicht existiert, müssen wir Dokumente hinzufügen
add_documents = not os.path.exists(db_location)

# 2. Daten laden
df_song = pd.read_json('lieder_datenbank.json')

# 3. Vector Store initialisieren (Verbindung aufbauen)
vector_store = Chroma(
    collection_name="song_text",
    persist_directory=db_location,
    embedding_function=embeddings
)

# 4. Dokumente verarbeiten und hinzufügen (nur wenn nötig)
if add_documents:
    # Splitter definieren: Zerlegt lange Texte in Häppchen (Chunks)
    # chunk_size 1000 ist ein sicherer Wert für mxbai-embed-large
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100
    )

    all_chunks = []

    # Songs einlesen und direkt splitten
    for i, row in tqdm(df_song.iterrows(), total=df_song.shape[0], desc="Splitting Songs"):
        combined_text = f"Titel: {row['titel']}\nText: {row['song_text']}"

        # Metadaten für jeden Chunk beibehalten
        metadata = {
            "nummer": row.get("nummer", ""),
            "melodie": row.get("melodie", ""),
            "original_index": i
        }

        # Erzeugt eine Liste von Document-Objekten aus einem Song
        chunks = text_splitter.create_documents(
            texts=[combined_text],
            metadatas=[metadata]
        )
        all_chunks.extend(chunks)

    # In Batches zu Chroma hinzufügen
    batch_size = 20  # Kleinere Batches verhindern Timeouts bei Ollama
    for i in tqdm(range(0, len(all_chunks), batch_size), desc="Uploading to Chroma"):
        batch = all_chunks[i:i + batch_size]
        vector_store.add_documents(batch)

# 5. Retriever bereitstellen
retriever = vector_store.as_retriever(
    search_kwargs={"k": 5}
)
