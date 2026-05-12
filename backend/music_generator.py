"""
Module pour la génération et manipulation de partitions avec music21
"""

from music21 import stream, note, chord, tempo, meter, midi, converter
import os

class MusicGenerator:
    """Générateur de partitions musicales"""
    
    def __init__(self):
        self.score = stream.Score()
        self.part = stream.Part()
        self.score.append(self.part)
    
    def create_simple_melody(self, notes_list, durations=None, tempo_bpm=120):
        """
        Crée une mélodie simple à partir d'une liste de notes
        
        Args:
            notes_list: Liste de notes (ex: ["C4", "D4", "E4", "F4"])
            durations: Liste des durées (1 = noire, 0.5 = croche, 2 = blanche)
            tempo_bpm: Tempo en battements par minute
        """
        if durations is None:
            # Par défaut : toutes les notes sont des noires
            durations = [1.0] * len(notes_list)
        
        # Ajouter le tempo
        self.part.append(tempo.MetronomeMark(number=tempo_bpm))
        
        # Créer les notes
        for pitch, dur in zip(notes_list, durations):
            n = note.Note(pitch)
            n.quarterLength = dur
            self.part.append(n)
        
        return self.score
    
    def create_chord_progression(self, chords_list, durations=None):
        """
        Crée une progression d'accords
        
        Args:
            chords_list: Liste d'accords (ex: ["C", "G", "Am", "F"])
            durations: Liste des durées pour chaque accord
        """
        if durations is None:
            durations = [2.0] * len(chords_list)  # 2 temps par accord par défaut
        
        for chord_name, dur in zip(chords_list, durations):
            c = chord.Chord(chord_name)
            c.quarterLength = dur
            self.part.append(c)
        
        return self.score
    
    def solfa_to_midi(self, solfa_sequence, output_path):
        """
        Convertit une séquence en notation solfa en fichier MIDI
        
        Exemple: "do ré mi fa sol la si do" -> fichier MIDI
        """
        # Correspondance solfa -> hauteur MIDI (C4 = do central)
        solfa_to_pitch = {
            "do": "C4", "do#": "C#4", "dob": "C-4",
            "ré": "D4", "ré#": "D#4", "réb": "D-4",
            "mi": "E4", "mi#": "E#4", "mib": "E-4",
            "fa": "F4", "fa#": "F#4", "fab": "F-4",
            "sol": "G4", "sol#": "G#4", "solb": "G-4",
            "la": "A4", "la#": "A#4", "lab": "A-4",
            "si": "B4", "si#": "B#4", "sib": "B-4"
        }
        
        notes = solfa_sequence.lower().split()
        midi_notes = []
        
        for note_name in notes:
            if note_name in solfa_to_pitch:
                midi_notes.append(solfa_to_pitch[note_name])
            else:
                raise ValueError(f"Note solfa inconnue: {note_name}")
        
        # Créer la mélodie
        self.create_simple_melody(midi_notes, tempo_bpm=100)
        
        # Exporter en MIDI
        self.score.write('midi', fp=output_path)
        return output_path
    
    def midi_to_solfa(self, midi_path):
        """
        Convertit un fichier MIDI en séquence solfa (basique)
        
        Note: Version simplifiée - ne gère que les mélodies simples
        """
        if not os.path.exists(midi_path):
            raise FileNotFoundError(f"Fichier MIDI introuvable: {midi_path}")
        
        # Importer le MIDI
        imported_score = converter.parse(midi_path)
        
        # Extraire les notes
        notes_list = []
        for element in imported_score.flat.notes:
            if hasattr(element, 'pitch'):
                # Récupérer le nom de la note (ex: "C4" -> "C")
                pitch_name = element.pitch.name  # "C", "D", etc.
                octave = element.pitch.octave  # 4, 5, etc.
                
                # Conversion simplifiée solfège -> solfa
                solfege_to_solfa = {
                    "C": "do", "C#": "do#", "C-": "dob",
                    "D": "ré", "D#": "ré#", "D-": "réb",
                    "E": "mi", "E#": "mi#", "E-": "mib",
                    "F": "fa", "F#": "fa#", "F-": "fab",
                    "G": "sol", "G#": "sol#", "G-": "solb",
                    "A": "la", "A#": "la#", "A-": "lab",
                    "B": "si", "B#": "si#", "B-": "sib"
                }
                
                if pitch_name in solfege_to_solfa:
                    solfa_note = solfege_to_solfa[pitch_name]
                    notes_list.append(solfa_note)
        
        return " ".join(notes_list)

# Fonctions simplifiées pour l'API
def generate_mp3_from_midi(midi_path, output_mp3_path):
    """
    Convertit un fichier MIDI en MP3
    Note: Nécessite fluidsynth ou un autre synthétiseur
    Version simplifiée pour l'instant
    """
    # Pour l'instant, on retourne juste un message
    # Dans une vraie implémentation, on utiliserait fluidsynth
    return {
        "status": "pending",
        "message": "Génération MP3 à partir de MIDI - À implémenter avec fluidsynth",
        "midi_file": midi_path,
        "output": output_mp3_path
    }

if __name__ == "__main__":
    # Test du générateur
    print("=== Test du générateur musical ===\n")
    
    gen = MusicGenerator()
    
    # Test 1: Créer une mélodie simple
    print("Test 1: Création de 'Au clair de la lune'")
    melody_notes = ["C4", "C4", "G4", "G4", "A4", "A4", "G4"]
    gen.create_simple_melody(melody_notes, tempo_bpm=120)
    gen.score.write('midi', fp="test_au_clair.mid")
    print(" Fichier MIDI créé: test_au_clair.mid\n")
    
    # Test 2: Solfa -> MIDI
    print("Test 2: Conversion solfa -> MIDI")
    gen2 = MusicGenerator()
    gen2.solfa_to_midi("do ré mi fa sol la si do", "test_gamme.mid")
    print(" Fichier MIDI créé: test_gamme.mid\n")
    
    print("=== Tous les tests music21 sont passés ! ===")