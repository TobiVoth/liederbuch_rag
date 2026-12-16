import pdfplumber
import re
import os
import json
from tqdm import tqdm
import pandas as pd

ordner_pfad = "./lieder_pdf"  # Pfad zu deinem Ordner
all_songs = []

# Regex-Patterns
meta_pattern_text = r"Text:\s*(.*)"
meta_pattern_melodie = r"Melodie:\s*(.*)"
pdf_dateien = [f for f in os.listdir(ordner_pfad) if f.lower().endswith(".pdf")]
# 1. Alle Dateien im Ordner durchgehen
for dateiname in tqdm(pdf_dateien, desc="Extrahiere Lieder", unit="pdf"):
    voller_pfad = os.path.join(ordner_pfad, dateiname)

    # Nur PDF-Dateien bearbeiten
    if dateiname.lower().endswith(".pdf"):
        voller_pfad = os.path.join(ordner_pfad, dateiname)

        with pdfplumber.open(voller_pfad) as pdf:
            full_text = ""
            for page in pdf.pages:
                text_seite = page.extract_text()
                if text_seite:
                    full_text += text_seite + "\n"

            # Text in Zeilen spalten und leere Zeilen entfernen
            zeilen = [z.strip() for z in full_text.split('\n') if z.strip()]

            if zeilen:
                titel = zeilen[0]

                # Metadaten suchen
                autor_text = re.search(meta_pattern_text, full_text)
                autor_melodie = re.search(meta_pattern_melodie, full_text)
                nummer = re.search(r"^(\d+)", dateiname)
                # Liedtext zusammenbauen (alles zwischen Titel und Meta-Angaben)
                song_parts = []
                for z in zeilen[1:]:
                    if "Text:" in z or "Melodie:" in z:
                        break
                    song_parts.append(z)

                full_text_lied = "\n".join(song_parts)

                # Daten in Dictionary speichern
                song_data = {
                    'nummer': int(nummer.group(1)),
                    'datei': dateiname,
                    'titel': titel,
                    'text': autor_text.group(1) if autor_text else "Unbekannt",
                    'melodie': autor_melodie.group(1) if autor_melodie else "Unbekannt",
                    'song_text': full_text_lied
                }
                all_songs.append(song_data)


output_file = "lieder_datenbank.json"


##df_csv = pd.df_t
# In die Datei schreiben
with open(output_file, "w", encoding="utf-8") as f:
    # indent=4 macht die Datei "hübsch" und lesbar (mit Einrückungen)
    # ensure_ascii=False sorgt dafür, dass Umlaute nicht als \u1234 gespeichert werden
    json.dump(all_songs, f, indent=4, ensure_ascii=False)