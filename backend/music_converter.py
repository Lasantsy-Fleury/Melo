"""
Module de conversion entre notations musicales
Solfa (do, ré, mi) <-> Solfège (C, D, E)
Support des accords (notes simultanées séparées par des espaces)
Support des silences (---)
"""

# Dictionnaires de conversion
SOLFA_TO_SOLFEGE = {
    "do": "C",
    "ré": "D",
    "mi": "E",
    "fa": "F",
    "sol": "G",
    "la": "A",
    "si": "B",
    "do#": "C#",
    "ré#": "D#",
    "fa#": "F#",
    "sol#": "G#",
    "la#": "A#",
    "dob": "Cb",
    "réb": "Db",
    "mib": "Eb",
    "fab": "Fb",
    "solb": "Gb",
    "lab": "Ab",
    "sib": "Bb",
    # Silence
    "---": "---",
    "silence": "---",
    "rest": "---"
}

SOLFEGE_TO_SOLFA = {v: k for k, v in SOLFA_TO_SOLFEGE.items()}

def is_chord(notes_str: str) -> bool:
    """
    Détecte si une séquence de notes est un accord (notes simultanées)
    Un accord est indiqué par des notes séparées par des virgules ou dans des parenthèses
    Exemples: "do,mi,sol" ou "(do mi sol)" ou ["do","mi","sol"]
    """
    # Format avec virgules
    if ',' in notes_str:
        return True
    # Format avec parenthèses
    if notes_str.startswith('(') and notes_str.endswith(')'):
        return True
    return False

def parse_chord(chord_str: str) -> list:
    """
    Parse une chaîne représentant un accord en liste de notes
    Exemples:
    "do,mi,sol" -> ["do", "mi", "sol"]
    "(do mi sol)" -> ["do", "mi", "sol"]
    """
    # Enlever les parenthèses si présentes
    chord_str = chord_str.strip('()')
    
    # Séparer par virgules ou espaces
    if ',' in chord_str:
        notes = chord_str.split(',')
    else:
        notes = chord_str.split()
    
    # Nettoyer chaque note
    return [note.strip().lower() for note in notes if note.strip()]

def convert_chord_solfa_to_solfege(chord_str: str) -> str:
    """
    Convertit un accord de solfa vers solfège
    
    Exemple: "do,mi,sol" -> "C,E,G"
    """
    notes = parse_chord(chord_str)
    converted_notes = []
    
    for note in notes:
        if note in SOLFA_TO_SOLFEGE:
            converted_notes.append(SOLFA_TO_SOLFEGE[note])
        else:
            raise ValueError(f"Note solfa invalide dans l'accord: {note}")
    
    # Return with commas to indicate chord
    return ','.join(converted_notes)

def convert_chord_solfege_to_solfa(chord_str: str) -> str:
    """
    Convertit un accord de solfège vers solfa
    
    Exemple: "C,E,G" -> "do,mi,sol"
    """
    # Vérifier si c'est un format d'accord avec virgules
    if ',' in chord_str:
        notes = chord_str.split(',')
    else:
        notes = chord_str.split()
    
    converted_notes = []
    
    for note in notes:
        note = note.strip()
        if note in SOLFEGE_TO_SOLFA:
            converted_notes.append(SOLFEGE_TO_SOLFA[note])
        else:
            raise ValueError(f"Note solfège invalide dans l'accord: {note}")
    
    return ','.join(converted_notes)

def convert_note_solfa_to_solfege(note_solfa: str) -> str:
    """
    Convertit une note en notation solfa vers solfège
    Supporte les accords automatiquement
    """
    note_solfa = note_solfa.lower().strip()
    
    # Détecter si c'est un accord
    if is_chord(note_solfa):
        return convert_chord_solfa_to_solfege(note_solfa)
    
    # Note simple
    if note_solfa in SOLFA_TO_SOLFEGE:
        return SOLFA_TO_SOLFEGE[note_solfa]
    else:
        raise ValueError(f"Note solfa invalide: {note_solfa}")

def convert_note_solfege_to_solfa(note_solfege: str) -> str:
    """
    Convertit une note en notation solfège vers solfa
    Supporte les accords automatiquement
    """
    note_solfege = note_solfege.strip().capitalize()
    
    # Détecter si c'est un accord (contient des virgules ou plusieurs notes)
    if ',' in note_solfege or len(note_solfege.split()) > 1:
        return convert_chord_solfege_to_solfa(note_solfege)
    
    # Note simple
    if note_solfege in SOLFEGE_TO_SOLFA:
        return SOLFEGE_TO_SOLFA[note_solfege]
    else:
        raise ValueError(f"Note solfège invalide: {note_solfege}")

def convert_sequence(sequence: str, direction: str) -> str:
    """
    Convertit une séquence de notes (séparées par des espaces)
    Supporte les accords entre parenthèses
    
    Exemple: "do (mi sol si) do" -> "C (E G B) C"
    """
    import re
    
    # Tokeniser la séquence en conservant les parenthèses
    tokens = re.findall(r'\([^()]+\)|\S+', sequence)
    converted = []
    
    for token in tokens:
        if token.startswith('('):
            # C'est un accord entre parenthèses
            if direction == "to_solfege":
                converted_note = convert_chord_solfa_to_solfege(token)
            else:
                converted_note = convert_chord_solfege_to_solfa(token)
            converted.append(f'({converted_note})')
        else:
            # Note simple ou silence
            if token == "---" or token == "silence" or token == "rest":
                converted.append("---")
            else:
                if direction == "to_solfege":
                    converted.append(convert_note_solfa_to_solfege(token))
                else:
                    converted.append(convert_note_solfege_to_solfa(token))
    
    return " ".join(converted)

# ============ NOUVEAU : SILENCES ET LIAISONS ============

def parse_sequence_with_articulations(sequence: str) -> list:
    """
    Parse une séquence musicale en identifiant:
    - Notes simples: "do", "C"
    - Accords: "(do mi sol)" ou "do,mi,sol"
    - Silences: "---", "_", "rest", "silence"
    - Liaisons: "do ~ ré" (legato) ou "do - mi" (slur)
    
    Retourne une liste de tokens avec leurs propriétés
    """
    import re
    
    tokens = []
    # Sépare les espaces mais garde les parenthèses et les liaisons
    words = re.findall(r'\([^()]+\)|[^\s\(\)]+', sequence)
    
    i = 0
    while i < len(words):
        token = words[i]
        
        # Vérifier si c'est un silence
        if token in ["---", "_", "rest", "silence", "…", "..."]:
            tokens.append({
                'type': 'rest',
                'value': '---',
                'duration': 1.0  # durée par défaut d'un silence
            })
            i += 1
            continue
        
        # Vérifier si c'est un accord
        if token.startswith('(') or ',' in token:
            tokens.append({
                'type': 'chord',
                'value': token,
                'duration': 1.0
            })
            i += 1
            continue
        
        # Note simple avec liaison possible
        note_value = token
        
        # Vérifier la liaison vers la note suivante
        has_tie = False
        slur_target = None
        
        if i + 1 < len(words) and words[i + 1] in ['~', '-', '--', '—']:
            has_tie = True
            # La note est liée à la suivante
            if i + 2 < len(words):
                slur_target = words[i + 2]
                i += 2  # Sauter le symbole de liaison et la note cible
            else:
                i += 1
        elif i > 0 and words[i - 1] in ['~', '-', '--', '—']:
            # Cette note est la cible d'une liaison
            has_tie = True
            # Ne pas incrémenter i ici, juste marquer la liaison
            # La source est gérée ailleurs
            pass
        
        tokens.append({
            'type': 'note',
            'value': note_value,
            'duration': 1.0,
            'has_tie': has_tie,
            'tie_target': slur_target
        })
        i += 1
    
    return tokens

def convert_sequence_advanced(sequence: str, direction: str) -> str:
    """
    Convertit une séquence avec silences et liaisons
    
    Exemples:
    "do ré --- mi fa ~ sol" -> "C D --- E F ~ G"
    """
    tokens = parse_sequence_with_articulations(sequence)
    converted_tokens = []
    
    for token in tokens:
        if token['type'] == 'rest':
            converted_tokens.append('---')
        
        elif token['type'] == 'chord':
            if direction == "to_solfege":
                converted = convert_chord_solfa_to_solfege(token['value'])
            else:
                converted = convert_chord_solfege_to_solfa(token['value'])
            
            # Conserver le format (parenthèses ou virgules)
            if token['value'].startswith('('):
                converted_tokens.append(f'({converted})')
            else:
                converted_tokens.append(converted)
        
        elif token['type'] == 'note':
            if direction == "to_solfege":
                converted = convert_note_solfa_to_solfege(token['value'])
            else:
                converted = convert_note_solfege_to_solfa(token['value'])
            
            # Ajouter le symbole de liaison si nécessaire
            if token['has_tie']:
                converted_tokens.append(f"{converted} ~")
            else:
                converted_tokens.append(converted)
    
    return " ".join(converted_tokens)

# Fonction pour obtenir la durée d'une note (à développer)
def get_note_duration(duration_symbol: str) -> float:
    """
    Convertit un symbole de durée en quarterLength
    
    Exemples:
    "r" (ronde) = 4.0
    "b" (blanche) = 2.0
    "n" (noire) = 1.0
    "c" (croche) = 0.5
    "dc" (double croche) = 0.25
    """
    duration_map = {
        "r": 4.0,    # ronde
        "b": 2.0,    # blanche
        "n": 1.0,    # noire
        "c": 0.5,    # croche
        "dc": 0.25,  # double croche
        "": 1.0      # défaut
    }
    return duration_map.get(duration_symbol, 1.0)

# Test
if __name__ == "__main__":
    print("=== Tests accords ===")
    print(f"do,mi,sol -> {convert_note_solfa_to_solfege('do,mi,sol')}")
    print(f"C,E,G -> {convert_note_solfege_to_solfa('C,E,G')}")
    print(f"Séquence avec accord: do (mi sol si) do -> {convert_sequence('do (mi sol si) do', 'to_solfege')}")