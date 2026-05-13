"""
Serveur principal FastAPI pour l'application de transformation musicale
"""

# 1. IMPORT DES BIBLIOTHÈQUES
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, RedirectResponse
from fastapi import BackgroundTasks
import os
from datetime import datetime
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware
from authlib.integrations.starlette_client import OAuth, OAuthError
from jose import jwt, JWTError
from datetime import timedelta
from urllib.parse import urlencode
from .music_converter import (
    convert_note_solfa_to_solfege, 
    convert_note_solfege_to_solfa, 
    convert_sequence,
    SOLFA_TO_SOLFEGE,
    SOLFEGE_TO_SOLFA
)
from .music_generator import MusicGenerator
from .midi_to_mp3 import convert_midi_file_to_mp3
from .pdf_exporter import PDFExporter, create_partition_from_solfa, export_to_pdf_file
import uuid
from .omr_light import extract_music_from_image
from .full_pipeline import process_partition_to_music
from .audio_transcriber import transcribe_mp3_to_solfa

# 2. CRÉATION DE L'APPLICATION FASTAPI
app = FastAPI(
    title="API de Transformation Musicale",
    description="Convertit partitions, audio et notation musicale",
    version="1.0.0"
)

SESSION_SECRET = os.getenv("SESSION_SECRET", "change-me")
JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://127.0.0.1:5173")

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    same_site="lax",
    https_only=False,
)

# 3. CONFIGURATION CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth = OAuth()

def register_oauth_client(name: str, config: dict):
    client_id = config.get("client_id")
    client_secret = config.get("client_secret")
    if not client_id or not client_secret:
        return
    oauth.register(name=name, **config)

register_oauth_client(
    "google",
    {
        "client_id": os.getenv("OAUTH_GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("OAUTH_GOOGLE_CLIENT_SECRET"),
        "server_metadata_url": "https://accounts.google.com/.well-known/openid-configuration",
        "client_kwargs": {"scope": "openid email profile"},
    },
)

register_oauth_client(
    "github",
    {
        "client_id": os.getenv("OAUTH_GITHUB_CLIENT_ID"),
        "client_secret": os.getenv("OAUTH_GITHUB_CLIENT_SECRET"),
        "access_token_url": "https://github.com/login/oauth/access_token",
        "authorize_url": "https://github.com/login/oauth/authorize",
        "api_base_url": "https://api.github.com/",
        "client_kwargs": {"scope": "read:user user:email"},
    },
)

register_oauth_client(
    "microsoft",
    {
        "client_id": os.getenv("OAUTH_MICROSOFT_CLIENT_ID"),
        "client_secret": os.getenv("OAUTH_MICROSOFT_CLIENT_SECRET"),
        "access_token_url": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        "authorize_url": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
        "api_base_url": "https://graph.microsoft.com/v1.0/",
        "client_kwargs": {"scope": "openid email profile"},
    },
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

class AdvancedSequenceRequest(BaseModel):
    sequence: str
    direction: str  # "to_solfege" ou "to_solfa"

class AdvancedMidiRequest(BaseModel):
    sequence: str
    tempo: int = 120

class PDFExportRequest(BaseModel):
    solfa_sequence: str
    title: str = "Ma Partition"
    composer: str = "Utilisateur"
    format: str = "pdf"  # "pdf" ou "musicxml"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class LocalLoginRequest(BaseModel):
    email: str
    password: str

# 5. DOSSIERS DE STOCKAGE
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
TEMP_DIR = "temp"
MIDI_DIR = "midi_outputs"

for directory in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR, MIDI_DIR]:
    os.makedirs(directory, exist_ok=True)

def create_token(payload: dict, expires_delta: timedelta) -> str:
    to_encode = payload.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)

def create_access_token(user: dict) -> str:
    return create_token(
        {
            "sub": user.get("id"),
            "name": user.get("name"),
            "email": user.get("email"),
            "picture": user.get("picture"),
            "provider": user.get("provider"),
            "type": "access",
        },
        timedelta(minutes=30),
    )

def create_refresh_token(user: dict) -> str:
    return create_token(
        {
            "sub": user.get("id"),
            "provider": user.get("provider"),
            "type": "refresh",
        },
        timedelta(days=30),
    )

def decode_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])

def auth_client_or_400(provider: str):
    client = oauth.create_client(provider)
    if not client:
        raise HTTPException(status_code=400, detail=f"OAuth provider non configure: {provider}")
    return client

async def fetch_oauth_user(provider: str, client, token, request: Request) -> dict:
    if provider == "google":
        profile = await client.parse_id_token(request, token)
        return {
            "id": profile.get("sub"),
            "name": profile.get("name"),
            "email": profile.get("email"),
            "picture": profile.get("picture"),
            "provider": provider,
        }

    if provider == "github":
        profile = await client.get("user", token=token)
        profile_data = profile.json()
        email = profile_data.get("email")
        if not email:
            emails = await client.get("user/emails", token=token)
            emails_data = emails.json()
            primary = next((item for item in emails_data if item.get("primary")), None)
            email = primary.get("email") if primary else None
        return {
            "id": profile_data.get("id"),
            "name": profile_data.get("name") or profile_data.get("login"),
            "email": email,
            "picture": profile_data.get("avatar_url"),
            "provider": provider,
        }

    if provider == "microsoft":
        profile = await client.get("me", token=token)
        profile_data = profile.json()
        return {
            "id": profile_data.get("id"),
            "name": profile_data.get("displayName"),
            "email": profile_data.get("mail") or profile_data.get("userPrincipalName"),
            "picture": None,
            "provider": provider,
        }

    raise HTTPException(status_code=400, detail="Provider non supporte")

def frontend_redirect(access_token: str, refresh_token: str, provider: str) -> RedirectResponse:
    params = urlencode(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "provider": provider,
            "expires_in": 1800,
        }
    )
    return RedirectResponse(f"{FRONTEND_URL}/login?{params}")

def get_bearer_token(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    return authorization.split(" ", 1)[1]

@app.get("/auth/{provider}")
async def auth_login(provider: str, request: Request):
    client = auth_client_or_400(provider)
    redirect_uri = request.url_for("auth_callback", provider=provider)
    return await client.authorize_redirect(request, redirect_uri)

@app.get("/auth/{provider}/callback", name="auth_callback")
async def auth_callback(provider: str, request: Request):
    client = auth_client_or_400(provider)
    try:
        token = await client.authorize_access_token(request)
    except OAuthError as error:
        raise HTTPException(status_code=400, detail=f"OAuth error: {error.error}")

    user = await fetch_oauth_user(provider, client, token, request)
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    return frontend_redirect(access_token, refresh_token, provider)

@app.get("/auth/me")
async def auth_me(authorization: str | None = Header(default=None)):
    token = get_bearer_token(authorization)
    try:
        payload = decode_token(token)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type")
    return {
        "name": payload.get("name"),
        "email": payload.get("email"),
        "picture": payload.get("picture"),
        "provider": payload.get("provider"),
    }

@app.post("/auth/login")
async def auth_login_local(request: LocalLoginRequest):
    local_email = os.getenv("AUTH_LOCAL_EMAIL")
    local_password = os.getenv("AUTH_LOCAL_PASSWORD")
    local_name = os.getenv("AUTH_LOCAL_NAME", "Utilisateur")
    if not local_email or not local_password:
        raise HTTPException(status_code=500, detail="Local auth not configured")

    if request.email != local_email or request.password != local_password:
        raise HTTPException(status_code=401, detail="Identifiants invalides")

    user = {
        "id": local_email,
        "name": local_name,
        "email": local_email,
        "picture": None,
        "provider": "local",
    }
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "provider": "local",
        "expires_in": 1800,
        "user": {
            "name": local_name,
            "email": local_email,
            "picture": None,
            "provider": "local",
        },
    }

@app.post("/auth/refresh")
async def refresh_token(request: RefreshTokenRequest):
    try:
        payload = decode_token(request.refresh_token)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    user = {
        "id": payload.get("sub"),
        "provider": payload.get("provider"),
    }
    access_token = create_access_token(user)
    return {"access_token": access_token, "expires_in": 1800}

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
    - outputs/
    - midi_outputs/
    - uploads/
    """
    # Chercher dans les dossiers possibles
    base_dir = os.path.dirname(__file__)
    possible_paths = [
        os.path.join("outputs", filename),
        os.path.join("midi_outputs", filename),
        os.path.join(UPLOAD_DIR, filename),
        os.path.join(base_dir, "outputs", filename),
        os.path.join(base_dir, "midi_outputs", filename),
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


@app.post("/partition/process")
async def process_partition_image(
    file: UploadFile = File(...),
    output_format: str = "all"  # all, midi, mp3, solfa
):
    """
    Pipeline complet: Image de partition -> Solfa -> MIDI -> MP3
    
    - file: Image (PNG, JPG, SVG) de partition musicale
    - output_format: "solfa", "midi", "mp3", "all"
    """
    # Sauvegarder l'image
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"partition_{timestamp}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Traiter avec le pipeline
    result = process_partition_to_music(filepath, output_format)
    
    if result["success"]:
        return {
            "success": True,
            "solfa_sequence": result.get("solfa_sequence"),
            "structure": result.get("structure"),
            "midi_url": result.get("midi_url"),
            "mp3_url": result.get("mp3_url"),
            "original_file": filename
        }
    else:
        raise HTTPException(status_code=500, detail=result.get("error"))


# Conversion avancée (avec silences et liaisons)
@app.post("/convert/advanced-sequence", response_model=ConversionResponse)
async def convert_advanced_sequence(request: AdvancedSequenceRequest):
    """
    Convertit une séquence avec silences et liaisons
    
    Exemple: "do ré --- mi fa ~ sol"
    """
    try:
        from .music_converter import convert_sequence_advanced
        
        if request.direction not in ["to_solfege", "to_solfa"]:
            raise HTTPException(status_code=400, detail="direction invalide")
        
        converted = convert_sequence_advanced(request.sequence, request.direction)
        
        return ConversionResponse(
            original=request.sequence,
            converted=converted,
            direction=request.direction
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne: {str(e)}")

# Génération MIDI avancée
@app.post("/convert/advanced-midi")
async def advanced_solfa_to_midi(request: AdvancedMidiRequest):
    """
    Convertit une séquence solfa avancée en MIDI
    Supporte: durées (note/0.5), silences (---), liaisons (~)
    
    Exemple: "do/0.5 ré/1.0 --- mi/0.5 fa/0.5 ~ sol/1.0"
    """
    try:
        import uuid
        from .music_generator import MusicGenerator
        
        filename = f"advanced_{uuid.uuid4().hex[:8]}.mid"
        filepath = os.path.join(MIDI_DIR, filename)
        
        generator = MusicGenerator()
        generator.parse_advanced_sequence(request.sequence, filepath)
        
        return {
            "success": True,
            "message": "MIDI avancé créé avec succès",
            "filename": filename,
            "download_url": f"/download/{filename}",
            "tempo": request.tempo
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")

# Export PDF - Générer une partition visuelle
@app.post("/export/pdf")
async def export_to_pdf(request: PDFExportRequest):
    """
    Génère une partition PDF à partir d'une séquence solfa
    
    Exemple:
    {
        "solfa_sequence": "do ré mi fa sol la si do",
        "title": "Ma première partition",
        "composer": "Moi"
    }
    """
    try:
        import uuid
        
        # Créer le générateur
        exporter = PDFExporter()
        
        # Créer la partition
        exporter.create_sheet_music_from_solfa(
            request.solfa_sequence,
            title=request.title,
            composer=request.composer
        )
        
        # Générer le nom du fichier
        filename = f"partition_{uuid.uuid4().hex[:8]}"
        
        if request.format == "pdf":
            output_path = os.path.join(OUTPUT_DIR, f"{filename}.pdf")
            result = exporter.export_to_pdf(output_path)
        else:
            output_path = os.path.join(OUTPUT_DIR, f"{filename}.musicxml")
            result = exporter.export_to_musicxml(output_path)
            result = {
                "status": "success",
                "message": "Fichier MusicXML généré",
                "musicxml_file": output_path,
                "download_url": f"/download/{os.path.basename(output_path)}"
            }
        
        if result.get("status") == "success":
            return {
                "success": True,
                "message": "Partition générée avec succès",
                "download_url": result.get("download_url"),
                "file": result.get("pdf_file") or result.get("musicxml_file"),
                "format": request.format
            }
        else:
            # Retourner le MusicXML pour conversion manuelle
            return {
                "success": True,
                "message": "Partition générée au format MusicXML (ouvrez avec MuseScore)",
                "download_url": result.get("download_url"),
                "musicxml_file": result.get("musicxml_file"),
                "instruction": "Téléchargez MuseScore gratuitement pour voir la partition"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur génération PDF: {str(e)}")


# Visualisation simplifiée - retourne une représentation ASCII de la partition
@app.post("/export/ascii")
async def export_ascii(request: PDFExportRequest):
    """
    Génère une représentation ASCII simple de la partition (pour visualisation rapide)
    """
    try:
        solfa_to_ascii = {
            "do": "♪", "ré": "♫", "mi": "♩", "fa": "♪", 
            "sol": "♫", "la": "♩", "si": "♪", "---": "◌"
        }
        
        notes = request.solfa_sequence.split()
        ascii_party = []
        
        for note in notes:
            if note in solfa_to_ascii:
                ascii_party.append(solfa_to_ascii[note])
            elif note.startswith('('):
                ascii_party.append("𝅘𝅥𝅯")  # Accord
            else:
                ascii_party.append("•")
        
        # Créer une portée simplifiée
        staff_line = "│ " + " ".join(ascii_party) + " │"
        
        return {
            "success": True,
            "ascii_representation": staff_line,
            "legend": "♪=do/ré, ♫=mi/fa, ♩=sol/la, ◌=silence, 𝅘𝅥𝅯=accord",
            "full_sequence": request.solfa_sequence
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")


# OMR - Détection de partitions dans les images
@app.post("/omr/extract")
async def extract_music_from_image_endpoint(
    file: UploadFile = File(...),
    method: str = "ocr"  # "ocr" ou "contour"
):
    """
    Extrait une séquence solfa à partir d'une image de partition
    
    - file: Image (PNG, JPG) de partition musicale
    - method: "ocr" (Tesseract) ou "contour" (détection contours)
    """
    # Vérifier le type de fichier
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Seules les images sont acceptées (PNG, JPG)")
    
    # Sauvegarder temporairement
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"omr_{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Extraire la musique
        result = extract_music_from_image(file_path, method)
        
        return {
            "success": True,
            "method": method,
            "solfa_sequence": result["solfa_sequence"],
            "confidence": result["confidence"],
            "message": result.get("note", "Extraction terminée"),
            "image_file": safe_filename
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur extraction OMR: {str(e)}")


@app.post("/transcribe/audio")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    Transcrit un fichier MP3 en séquence solfa
    """
    if not file.content_type.startswith('audio/'):
        raise HTTPException(status_code=400, detail="Seuls les fichiers audio sont acceptés")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"audio_{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        result = transcribe_mp3_to_solfa(file_path)

        return {
            "success": True,
            "solfa_sequence": result.get("solfa_sequence"),
            "confidence": result.get("confidence"),
            "message": result.get("note"),
            "audio_file": safe_filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur transcription audio: {str(e)}")

@app.get("/list-outputs")
async def list_outputs():
    """Liste tous les fichiers disponibles"""
    import os
    
    base_dir = os.path.dirname(__file__)
    files = []
    search_dirs = [
        ("outputs", os.path.join("outputs")),
        ("midi_outputs", os.path.join("midi_outputs")),
        ("uploads", os.path.join("uploads")),
        ("outputs", os.path.join(base_dir, "outputs")),
        ("midi_outputs", os.path.join(base_dir, "midi_outputs")),
        ("uploads", os.path.join(base_dir, "uploads")),
    ]

    def file_type(filename: str) -> str:
        lower = filename.lower()
        if lower.endswith(".mid") or lower.endswith(".midi"):
            return "midi"
        if lower.endswith(".mp3") or lower.endswith(".wav"):
            return "audio"
        if lower.endswith(".musicxml") or lower.endswith(".xml"):
            return "musicxml"
        if lower.endswith(".pdf"):
            return "pdf"
        if lower.endswith(".png") or lower.endswith(".jpg") or lower.endswith(".jpeg"):
            return "image"
        return "other"

    seen = set()
    for dir_label, dir_path in search_dirs:
        if os.path.exists(dir_path):
            for f in os.listdir(dir_path):
                full_path = os.path.join(dir_path, f)
                if not os.path.isfile(full_path):
                    continue
                if full_path in seen:
                    continue
                seen.add(full_path)
                files.append({
                    "name": f,
                    "path": full_path,
                    "size": os.path.getsize(full_path),
                    "type": file_type(f),
                    "directory": dir_label,
                    "created_at": datetime.fromtimestamp(
                        os.path.getmtime(full_path)
                    ).isoformat(),
                    "download_url": f"/download/{f}",
                })
    
    return {"files": files}


@app.delete("/outputs/{filename}")
async def delete_output(filename: str):
    """Supprime un fichier genere (outputs, midi_outputs, uploads)."""
    base_dir = os.path.dirname(__file__)
    candidate_paths = [
        os.path.join("outputs", filename),
        os.path.join("midi_outputs", filename),
        os.path.join("uploads", filename),
        os.path.join(base_dir, "outputs", filename),
        os.path.join(base_dir, "midi_outputs", filename),
        os.path.join(base_dir, "uploads", filename),
    ]

    for path in candidate_paths:
        if os.path.exists(path):
            os.remove(path)
            return {"success": True, "filename": filename}

    raise HTTPException(status_code=404, detail=f"Fichier non trouvé: {filename}")
        
# 14. LANCEMENT DU SERVEUR
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)