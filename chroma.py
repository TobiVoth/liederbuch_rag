import chromadb
import pandas as pd
import umap
import plotly.express as px
import numpy as np

# 1. Verbindung herstellen
client = chromadb.PersistentClient(path="./chrome_vector_store_songs")
collection = client.get_collection(name="song_text")

# 2. Daten abrufen
results = collection.get(include=['embeddings', 'documents', 'metadatas'])

if results['embeddings'] is None or len(results['embeddings']) == 0:
    print("Keine Daten gefunden.")
else:
    embeddings = np.array(results['embeddings'])
    metadatas = results['metadatas']
    documents = results['documents']

    # 3. Chunks zu Songs zusammenführen
    song_data = {}
    for i, meta in enumerate(metadatas):
        # Wir nutzen den Titel als Schlüssel für die Gruppierung
        # Falls kein Titel da ist, nehmen wir die Nummer oder 'Unbekannt'
        s_title = meta.get('titel') or meta.get('nummer') or 'Unbekannter Song'

        if s_title not in song_data:
            song_data[s_title] = {'embeds': [], 'texts': []}

        song_data[s_title]['embeds'].append(embeddings[i])
        song_data[s_title]['texts'].append(documents[i])

    # Aggregation
    agg_embeddings = []
    agg_texts = []
    agg_titles = []

    for s_title, data in song_data.items():
        agg_embeddings.append(np.mean(data['embeds'], axis=0))
        # Den gesamten Songtext für den Hover zusammenbauen
        full_text = " ".join(data['texts'])
        # Wir kürzen den Text im Hover etwas, damit das Fenster nicht den ganzen Bildschirm füllt
        agg_texts.append(full_text[:800] + "..." if len(full_text) > 800 else full_text)
        agg_titles.append(s_title)

    # 4. UMAP Projektion
    print(f"Berechne 3D-Projektion für {len(agg_embeddings)} Songs...")
    reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, n_components=3, random_state=42)
    projection = reducer.fit_transform(agg_embeddings)

    # 5. DataFrame für Plotly
    df_plot = pd.DataFrame({
        'x': projection[:, 0],
        'y': projection[:, 1],
        'z': projection[:, 2],
        'titel': agg_titles,
        'songtext': agg_texts
    })

    # 6. 3D-Plot erstellen
    fig = px.scatter_3d(
        df_plot,
        x='x', y='y', z='z',
        hover_name='titel',  # Der Titel erscheint fett oben im Hover-Fenster
        hover_data={
            'titel': False,  # Zeigt den Text an
            'x': False, 'y': False, 'z': False  # Versteckt die Koordinaten
        },
        title='Song-Ebene 3D Explorer',
        opacity=0.7
    )

    # Marker-Design
    fig.update_traces(marker=dict(size=5, line=dict(width=1)))

    fig.show()