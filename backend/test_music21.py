"""
Script de test pour vérifier que music21 fonctionne correctement
"""

from music21 import converter, corpus, note, stream, midi

def test_basic_creation():
    """Test 1 : Créer une simple note"""
    print("=== Test 1: Création d'une note ===")
    do_note = note.Note("C4")
    print(f"Note créée: {do_note}")
    print(f"Hauteur: {do_note.pitch}")
    print(f"Durée: {do_note.quarterLength}")
    print(" Succès: La note a été créée\n")

def test_scale_creation():
    """Test 2 : Créer une gamme majeure"""
    print("=== Test 2: Création d'une gamme ===")
    from music21 import scale
    
    # Gamme de Do majeur
    c_major = scale.MajorScale("C4")
    notes = c_major.getPitches()
    
    print(f"Gamme de Do majeur: {[str(n) for n in notes]}")
    print(" Succès: La gamme a été créée\n")

def test_stream_creation():
    """Test 3 : Créer un flux musical (plusieurs notes)"""
    print("=== Test 3: Création d'un flux musical ===")
    melody = stream.Stream()
    
    # Ajouter quelques notes
    notes_to_add = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
    for pitch in notes_to_add:
        n = note.Note(pitch)
        n.quarterLength = 0.5  # Durée: croche
        melody.append(n)
    
    print(f"Flux créé avec {len(melody.notes)} notes")
    print(f"Durée totale: {melody.duration.quarterLength} temps")
    print(" Succès: Le flux musical a été créé\n")
    
    return melody

def test_midi_export():
    """Test 4 : Exporter en MIDI"""
    print("=== Test 4: Export MIDI ===")
    melody = test_stream_creation()
    
    # Exporter en fichier MIDI
    output_path = "test_melody.mid"
    melody.write('midi', fp=output_path)
    
    print(f" Fichier MIDI créé: {output_path}")
    print(f"   Emplacement: {os.path.abspath(output_path)}\n")
    
    return output_path

def test_midi_import():
    """Test 5 : Importer un fichier MIDI"""
    print("=== Test 5: Import MIDI ===")
    midi_path = "test_melody.mid"
    
    if os.path.exists(midi_path):
        imported = converter.parse(midi_path)
        print(f" Fichier MIDI importé avec succès")
        print(f"   Type: {type(imported)}")
        print(f"   Nombre d'éléments: {len(imported.flat.notes)}")
    else:
        print(f" Fichier {midi_path} non trouvé")
    
    print()

if __name__ == "__main__":
    import os
    
    print("=" * 50)
    print(" TEST DE MUSIC21")
    print("=" * 50)
    print()
    
    try:
        test_basic_creation()
        test_scale_creation()
        test_stream_creation()
        test_midi_export()
        test_midi_import()
        
        print("=" * 50)
        print(" TOUS LES TESTS ONT RÉUSSI !")
        print("=" * 50)
        
    except Exception as e:
        print(f" Erreur: {e}")
        print("   Vérifie que music21 est bien installé")