import requests
from bs4 import BeautifulSoup
import os
import time

def get_links_from_url(url):
    # 1. HTML von der Webseite abrufen
    try:
        response = requests.get(url)
        # Prüfen, ob die Anfrage erfolgreich war (Status Code 200)
        response.raise_for_status()
        html_data = response.text
    except Exception as e:
        print(f"Fehler beim Laden der Seite: {e}")
        return []

    # 2. HTML parsen mit BeautifulSoup
    soup = BeautifulSoup(html_data, 'lxml')
    extracted_data = []

    # 3. Tabellenzeilen suchen (deine Logik)
    rows = soup.find_all('tr')

    for row in rows:
        # Alle Spalten (td) der aktuellen Zeile finden
        cols = row.find_all('td')

        # Prüfen, ob die Zeile überhaupt Spalten hat (vermeidet Fehler bei leeren Zeilen)
        if len(cols) > 0:
            # Die Nummer steht im ersten td (Index 0)
            nummer = cols[0].get_text(strip=True)

            # Der Link zum Lied steht normalerweise in der zweiten Spalte
            link_tag = row.find('a', href=True)

            if link_tag and "lied_" in link_tag['href']:
                extracted_data.append({
                    "nummer": nummer,
                    "titel": link_tag.get_text(strip=True),
                    "url": link_tag['href']
                })

    return extracted_data


# BEISPIEL ANWENDUNG
target_url = "https://www.evangeliums.net/lieder/liederbuch_gemeinde_gesangbuch_singt_von_jesus.html"  # Hier die echte URL einfügen
links = get_links_from_url(target_url)



def transform_url(lied_url):
    # Beispiel: "lied_singet_von_jesus.html" -> "singet_von_jesus"
    clean_name = lied_url.removeprefix("lied_").removesuffix(".html")
    pdf_url = f"pdf.php?url={clean_name}"
    return pdf_url




website_base = "https://www.evangeliums.net/lieder/"

TARGET_DIR = "lieder_pdf"


def download_all_pdfs():
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)

    for lied_path in links:
        # 1. Die Unterseite des Liedes aufrufen
        full_lied_url = website_base + transform_url(lied_path['url'])
        print(f"Besuche Seite: {full_lied_url} {lied_path['nummer']}")

        try:



            # Dateiname generieren
            filename = lied_path['nummer'] + " " + lied_path['url'].removeprefix("lied_").removesuffix(".html") + ".pdf"

            save_path = os.path.join(TARGET_DIR, filename)



            pdf_res = requests.get(full_lied_url)
            with open(save_path, 'wb') as f:
                f.write(pdf_res.content)

            # Kleine Pause, um den Server nicht zu stressen
            time.sleep(1)


        except Exception as e:
            print(f"  !! Fehler bei {lied_path}: {e}")

download_all_pdfs()