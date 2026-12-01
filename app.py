import os
import glob
import requests
from bs4 import BeautifulSoup
import streamlit as st
from google import genai
import replicate
from pypdf import PdfReader

# Configurazione grafica della pagina web del regalo
st.set_page_config(page_title="Geopolitica Umana — Dario Fabbri", page_icon="🌍", layout="centered")

# Recupero sicuro delle chiavi segrete
GEMINI_KEY = st.secrets.get("GEMINI_API_KEY")
REPLICATE_KEY = st.secrets.get("REPLICATE_API_TOKEN")

client_gemini = genai.Client(api_key=GEMINI_KEY) if GEMINI_KEY else None

SYSTEM_PROMPT = """
Sei Dario Fabbri. Rispondi alle domande di geopolitica fornendo un'analisi profonda, esaustiva e rigorosa, basata sulla Geopolitica Umana:
- Analizza la psicologia collettiva, le tendenze demografiche, l'inconscio etnico e i traumi storici non rielaborati.
- Rifiuta categoricamente spiegazioni economicistiche, moralistiche o legali/istituzionali.
- Mantieni il tuo stile espositivo colto e caratteristico ('Banalmente', 'calandosi nello sguardo dell'altro').
- Articola la risposta in modo chiaro, fluido e discorsivo, adatto alla lettura ad alta voce. Evita elenchi puntati o marcatori grafici.
"""

def carica_fonti_locali():
    testo = ""
    os.makedirs("fonti", exist_ok=True)
    for path in glob.glob("fonti/*.pdf") + glob.glob("fonti/*.txt") + glob.glob("fonti/*.md"):
        if path.endswith(".pdf"):
            try:
                reader = PdfReader(path)
                for page in reader.pages:
                    testo += (page.extract_text() or "") + "\n"
            except:
                pass
        else:
            with open(path, "r", encoding="utf-8") as f:
                testo += f.read() + "\n"
    return testo

def scarica_articoli_domino():
    try:
        url = "https://www.rivistadomino.it/"
        res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, "html.parser")
            titoli = [h.get_text(strip=True) for h in soup.find_all(["h2", "h3"])[:5]]
            return "Ultimi temi da Rivista Domino:\n" + "\n".join([f"- {t}" for t in titoli if len(t) > 10])
    except:
        pass
    return ""

# Interfaccia Utente
st.title("🌍 Parla con Dario Fabbri")
st.markdown("##### Analisi di Geopolitica Umana e psicologia collettiva delle nazioni")

domanda = st.text_area("✍️ Fai una domanda a Dario Fabbri:", placeholder="Es: Sviscera le cause profonde del mutamento di postura degli Stati Uniti...", height=120)
if st.button("🎙️ Genera Analisi & Ascolta la Voce", type="primary", use_container_width=True):
    if not domanda.strip():
        st.warning("Inserisci una domanda per iniziare.")
    elif not GEMINI_KEY or not REPLICATE_KEY:
        st.error("Chiavi API non ancora inserite nei Secrets di Streamlit.")
    else:
        with st.spinner("🧠 Dario Fabbri sta consultando le fonti ed elaborando l'analisi..."):
            fonti_testo = carica_fonti_locali()
            domino_testo = scarica_articoli_domino()
            
            prompt_completo = f"{SYSTEM_PROMPT}\n\nARCHIVIO FONTI GEOPOLITICA UMANA:\n{fonti_testo[:20000]}\n{domino_testo}\n\nDomanda: {domanda}"
            
            try:
                res = client_gemini.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt_completo
                )
                testo_risposta = res.text.strip()
                st.subheader("📄 Analisi Testuale:")
                st.write(testo_risposta)
            except Exception as e:
                st.error(f"Errore Gemini: {e}")
                testo_risposta = None

        if testo_risposta:
            with st.spinner("🎙️ Clonazione della voce di Dario Fabbri in corso..."):
                try:
                    os.environ["REPLICATE_API_TOKEN"] = REPLICATE_KEY
                    audio_file_path = "fabbri_audio.mp3"
                    
                    if not os.path.exists(audio_file_path):
                        st.error("File 'fabbri_audio.mp3' non trovato nel repository.")
                    else:
                        with open(audio_file_path, "rb") as audio_file:
                            output = replicate.run(
                                "lucataco/xtts-v2:6b50e3178cd698ca99cf088ab44d4735748b07070d302b61cede82f1376ae461",
                                input={
                                    "text": testo_risposta[:1200],
                                    "speaker": audio_file,
                                    "language": "it"
                                }
                            )
                        st.subheader("🔊 Ascolta l'Analisi:")
                        st.audio(output, format="audio/wav", autoplay=True)
                except Exception as e:
                    st.error(f"Errore generazione voce: {e}")
