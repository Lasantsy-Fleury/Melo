"""
Serveur principal FastAPI pour l'application de transformation musicale
"""

# 1. IMPORT DES BIBLIOTHÈQUES
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi import BackgroundTasks
import os
from datetime import datetime
from pydantic import BaseModel
from .music_converter import (
    convert_note_solfa_to_solfege, 
    convert_note_solfege_to_solfa, 
    convert_sequence,
    SOLFA_TO_SOLFEGE,
    SOLFEGE_TO_SOLFA
)
from .music_generator import MusicGenerator
from .midi_to_mp3 import convert_midi_file_to_mp3
import uuid

# 2. CRÉATION DE L'APPLICATION FASTAPI
app = FastAPI(
    title="API de Transformation Musicale",
    description="Convertit partitions, audio et notation musicale",
    version="1.0.0"
)

# 3. CONFIGURATION CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. MODÈLES DE DONNÉES
class NoteConversionRequest(BaseModel):
    note: str
    direction: str

class SequenceConversionRequest(BaseModel):
    sequence: str
    direction: str

class ConversionResponse(BaseModel):
    original: str
    converted: str
    direction: str

class SolfaToMidiRequest(BaseModel):
    solfa_sequence: str
    tempo: int = 120  # BPM par défaut

class MidiToSolfaRequest(BaseModel):
    midi_filename: str  # Nom du fichier MIDI à convertir

class MidiToMp3Request(BaseModel):
    midi_filename: str
    output_name: str = None  # Optionnel

# 5. DOSSIERS DE STOCKAGE
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
TEMP_DIR = "temp"
MIDI_DIR = "midi_outputs"

for directory in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR, MIDI_DIR]:
    os.makedirs(directory, exist_ok=True)

# 6. ROUTE DE TEST
@app.get("/")
def read_root():
    return {
        "message": "Bienvenue sur l'API de Transformation Musicale !",
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "endpoints_disponibles": [
            "GET /",
            "GET /health",
            "POST /convert/note",
            "POST /convert/sequence",
            "POST /convert/solfa-to-midi",
            "POST /convert/midi-to-solfa",
            "GET /download/{filename}",
            "POST /upload"
        ]
    }

# 7. ROUTE DE SANTÉ
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "directories": {
            "uploads": os.path.exists(UPLOAD_DIR),
            "outputs": os.path.exists(OUTPUT_DIR),
            "temp": os.path.exists(TEMP_DIR),
            "midi_outputs": os.path.exists(MIDI_DIR)
        },
        "converters": {
            "solfa_to_solfege": len(SOLFA_TO_SOLFEGE),
            "solfege_to_solfa": len(SOLFEGE_TO_SOLFA)
        }
    }

# 8. Conversion d'une note seule
@app.post("/convert/note", response_model=ConversionResponse)
async def convert_note(request: NoteConversionRequest):
    try:
        if request.direction == "to_solfege":
            converted = convert_note_solfa_to_solfege(request.note)
        elif request.direction == "to_solfa":
            converted = convert_note_solfege_to_solfa(request.note)
        else:
            raise HTTPException(status_code=400, detail="direction doit être 'to_solfege' ou 'to_solfa'")
        
        return ConversionResponse(
            original=request.note,
            converted=converted,
            direction=request.direction
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne: {str(e)}")

# 9. Conversion d'une séquence de notes
@app.post("/convert/sequence", response_model=ConversionResponse)
async def convert_sequence_endpoint(request: SequenceConversionRequest):
    try:
        converted = convert_sequence(request.sequence, request.direction)
        return ConversionResponse(
            original=request.sequence,
            converted=converted,
            direction=request.direction
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne: {str(e)}")

# 10. NOUVEAU : Convertir une séquence solfa en fichier MIDI
@app.post("/convert/solfa-to-midi")
async def solfa_to_midi(request: SolfaToMidiRequest):
    """
    Convertit une séquence en notation solfa en fichier MIDI téléchargeable
    
    Exemple POST:
    {
        "solfa_sequence": "do ré mi fa sol la si do",
        "tempo": 120
    }
    """
    try:
        # Générer un nom de fichier unique
        filename = f"solfa_{uuid.uuid4().hex[:8]}.mid"
        filepath = os.path.join(MIDI_DIR, filename)
        
        # Créer le générateur
        generator = MusicGenerator()
        
        # Convertir solfa en notes MIDI
        solfa_to_pitch = {
            "do": "C4", "do#": "C#4", "dob": "C-4",
            "ré": "D4", "ré#": "D#4", "réb": "D-4",
            "mi": "E4", "mi#": "E#4", "mib": "E-4",
            "fa": "F4", "fa#": "F#4", "fab": "F-4",
            "sol": "G4", "sol#": "G#4", "solb": "G-4",
            "la": "A4", "la#": "A#4", "lab": "A-4",
            "si": "B4", "si#": "B#4", "sib": "B-4"
        }
        
        notes = request.solfa_sequence.lower().split()
        midi_notes = []
        
        for note_name in notes:
            if note_name in solfa_to_pitch:
                midi_notes.append(solfa_to_pitch[note_name])
            else:
                raise HTTPException(status_code=400, detail=f"Note solfa inconnue: {note_name}")
        
        # Créer la mélodie avec le tempo spécifié
        generator.create_simple_melody(midi_notes, tempo_bpm=request.tempo)
        
        # Sauvegarder le fichier MIDI
        generator.score.write('midi', fp=filepath)
        
        return {
            "success": True,
            "message": "Fichier MIDI créé avec succès",
            "filename": filename,
            "download_url": f"/download/{filename}",
            "note_count": len(midi_notes),
            "tempo": request.tempo
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la création du MIDI: {str(e)}")

# 11. NOUVEAU : Convertir un fichier MIDI en notation solfa
@app.post("/convert/midi-to-solfa")
async def midi_to_solfa(request: MidiToSolfaRequest):
    """
    Convertit un fichier MIDI existant en séquence solfa
    
    Exemple POST:
    {
        "midi_filename": "solfa_abc123.mid"
    }
    """
    try:
        filepath = os.path.join(MIDI_DIR, request.midi_filename)
        
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail=f"Fichier MIDI non trouvé: {request.midi_filename}")
        
        # Importer et analyser le MIDI
        from music21 import converter
        
        score = converter.parse(filepath)
        
        # Extraire les notes solfa
        solfa_notes = []
        solfege_to_solfa = {
            "C": "do", "C#": "do#", "C-": "dob",
            "D": "ré", "D#": "ré#", "D-": "réb",
            "E": "mi", "E#": "mi#", "E-": "mib",
            "F": "fa", "F#": "fa#", "F-": "fab",
            "G": "sol", "G#": "sol#", "G-": "solb",
            "A": "la", "A#": "la#", "A-": "lab",
            "B": "si", "B#": "si#", "B-": "sib"
        }
        
        for element in score.flat.notes:
            if hasattr(element, 'pitch'):
                pitch_name = element.pitch.name
                if pitch_name in solfege_to_solfa:
                    solfa_notes.append(solfege_to_solfa[pitch_name])
        
        if not solfa_notes:
            return {
                "success": True,
                "message": "Aucune note trouvée dans le fichier MIDI",
                "solfa_sequence": "",
                "note_count": 0
            }
        
        return {
            "success": True,
            "message": "Conversion MIDI -> solfa réussie",
            "solfa_sequence": " ".join(solfa_notes),
            "note_count": len(solfa_notes),
            "filename": request.midi_filename
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la conversion: {str(e)}")

# 12. NOUVEAU : Convertir un fichier MIDI en MP3
@app.post("/convert/midi-to-mp3")
async def midi_to_mp3(request: MidiToMp3Request):
    """
    Convertit un fichier MIDI en MP3 (ou WAV)
    
    Exemple POST:
    {
        "midi_filename": "solfa_7d250b56.mid"
    }
    """
    try:
        result = convert_midi_file_to_mp3(
            request.midi_filename,
            request.output_name
        )
        
        if result["success"]:
            return {
                "success": True,
                "message": result["message"],
                "output_file": result["output_file"],
                "format": result["format"],
                "download_url": f"/download/{os.path.basename(result['output_file'])}"
            }
        else:
            raise HTTPException(status_code=500, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la conversion: {str(e)}")

@app.post("/convert/midi-to-mp3-simple")
async def midi_to_mp3_simple(request: MidiToMp3Request):
    """
    Version simplifiée - retourne juste les infos du fichier MIDI
    """
    midi_path = os.path.join(MIDI_DIR, request.midi_filename)
    
    if not os.path.exists(midi_path):
        raise HTTPException(status_code=404, detail="Fichier MIDI non trouvé")
    
    return {
        "success": True,
        "message": "Fichier MIDI trouvé. La conversion MP3 complète nécessite FluidSynth",
        "midi_file": request.midi_filename,
        "midi_path": midi_path,
        "midi_size": os.path.getsize(midi_path),
        "note": "Pour écouter ce fichier, utilise un lecteur MIDI comme VLC Media Player"
    }

# 12. NOUVEAU : Télécharger un fichier (MIDI ou autre)
@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    Télécharge un fichier depuis le serveur
    
    Chemins recherchés:
    - midi_outputs/ (pour les fichiers MIDI)
    - uploads/ (pour les fichiers uploadés)
    """
    # Chercher dans les dossiers possibles
    possible_paths = [
        os.path.join(MIDI_DIR, filename),
        os.path.join(UPLOAD_DIR, filename),
        os.path.join(OUTPUT_DIR, filename)
    ]
    
    for filepath in possible_paths:
        if os.path.exists(filepath):
            return FileResponse(
                path=filepath,
                filename=filename,
                media_type='application/octet-stream'
            )
    
    raise HTTPException(status_code=404, detail=f"Fichier non trouvé: {filename}")

# 13. ROUTE D'UPLOAD
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    allowed_types = ["application/pdf", "image/jpeg", "image/png", "audio/mpeg", "audio/midi", "audio/mid"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Type de fichier non supporté. Utilisez: PDF, JPG, PNG, MP3 ou MIDI"
        )
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        return {
            "message": "Fichier uploadé avec succès",
            "filename": safe_filename,
            "original_name": file.filename,
            "size": len(content),
            "type": file.content_type,
            "path": file_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la sauvegarde: {str(e)}")

# 14. LANCEMENT DU SERVEUR
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)