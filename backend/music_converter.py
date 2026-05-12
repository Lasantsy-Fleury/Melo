"""
Module de conversion entre notations musicales
Solfa (do, ré, mi) <-> Solfège (C, D, E)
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
    "sib": "Bb"
}

SOLFEGE_TO_SOLFA = {v: k for k, v in SOLFA_TO_SOLFEGE.items()}

# Notes altérées (dièses et bémols)
ACCIDENTALS = {
    "#": "dièse",
    "b": "bémol"
}

def convert_note_solfa_to_solfege(note_solfa: str) -> str:
    """
    Convertit une note en notation solfa vers solfège
    
    Exemples:
    "do" -> "C"
    "fa#" -> "F#"
    "sib" -> "Bb"
    """
    # Nettoyer la note (minuscules, sans espaces)
    note_solfa = note_solfa.lower().strip()
    
    # Vérifier si la note existe dans le dictionnaire
    if note_solfa in SOLFA_TO_SOLFEGE:
        return SOLFA_TO_SOLFEGE[note_solfa]
    else:
        raise ValueError(f"Note solfa invalide: {note_solfa}. Utilise do, ré, mi, fa, sol, la, si (avec # ou b)")

def convert_note_solfege_to_solfa(note_solfege: str) -> str:
    """
    Convertit une note en notation solfège vers solfa
    
    Exemples:
    "C" -> "do"
    "F#" -> "fa#"
    "Bb" -> "sib"
    """
    # Nettoyer la note (première lettre majuscule, puis # ou b)
    note_solfege = note_solfege.strip().capitalize()
    
    # Vérifier si la note existe dans le dictionnaire
    if note_solfege in SOLFEGE_TO_SOLFA:
        return SOLFEGE_TO_SOLFA[note_solfege]
    else:
        raise ValueError(f"Note solfège invalide: {note_solfege}. Utilise C, D, E, F, G, A, B (avec # ou b)")

def convert_sequence(sequence: str, direction: str) -> str:
    """
    Convertit une séquence de notes (séparées par des espaces)
    
    direction: "to_solfege" ou "to_solfa"
    """
    notes = sequence.split()
    converted = []
    
    for note in notes:
        if direction == "to_solfege":
            converted.append(convert_note_solfa_to_solfege(note))
        elif direction == "to_solfa":
            converted.append(convert_note_solfege_to_solfa(note))
        else:
            raise ValueError("direction doit être 'to_solfege' ou 'to_solfa'")
    
    return " ".join(converted)

# Test rapide (si exécuté directement)
if __name__ == "__main__":
    # Tests
    print("=== Tests de conversion ===")
    print(f"do -> {convert_note_solfa_to_solfege('do')}")  # C
    print(f"fa# -> {convert_note_solfa_to_solfege('fa#')}")  # F#
    print(f"C -> {convert_note_solfege_to_solfa('C')}")  # do
    print(f"Bb -> {convert_note_solfege_to_solfa('Bb')}")  # sib
    print(f"Séquence: do mi sol -> {convert_sequence('do mi sol', 'to_solfege')}")  # C E G