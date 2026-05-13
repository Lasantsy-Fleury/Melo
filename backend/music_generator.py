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

    def create_chord_melody(self, chords_list, durations=None, tempo_bpm=120):
        """
        Crée une mélodie avec accords
        
        Args:
            chords_list: Liste d'accords (ex: ["C,E,G", "F,A,C", "G,B,D"])
            durations: Liste des durées pour chaque accord
            tempo_bpm: Tempo en battements par minute
        """
        if durations is None:
            durations = [2.0] * len(chords_list)
        
        # Ajouter le tempo
        self.part.append(tempo.MetronomeMark(number=tempo_bpm))
        
        for chord_str, dur in zip(chords_list, durations):
            # Parser l'accord (format: "C,E,G" ou "C E G")
            if ',' in chord_str:
                pitches = chord_str.split(',')
            else:
                pitches = chord_str.split()
            
            # Créer l'accord
            c = chord.Chord(pitches)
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

    def solfa_chord_to_midi(self, solfa_sequence_with_chords, output_path):
        """
        Convertit une séquence solfa avec accords en fichier MIDI
        
        Exemple: "do (mi sol si) do" -> accord sur la deuxième note
        """
        import re
        
        solfa_to_pitch = {
            "do": "C4", "do#": "C#4", "dob": "C-4",
            "ré": "D4", "ré#": "D#4", "réb": "D-4",
            "mi": "E4", "mi#": "E#4", "mib": "E-4",
            "fa": "F4", "fa#": "F#4", "fab": "F-4",
            "sol": "G4", "sol#": "G#4", "solb": "G-4",
            "la": "A4", "la#": "A#4", "lab": "A-4",
            "si": "B4", "si#": "B#4", "sib": "B-4"
        }
        
        # Tokeniser
        tokens = re.findall(r'\([^()]+\)|\S+', solfa_sequence_with_chords)
        midi_sequence = []
        
        for token in tokens:
            if token.startswith('('):
                # Accord
                chord_notes = token.strip('()')
                if ',' in chord_notes:
                    note_names = chord_notes.split(',')
                else:
                    note_names = chord_notes.split()
                
                # Convertir chaque note de l'accord
                chord_pitches = []
                for note_name in note_names:
                    if note_name in solfa_to_pitch:
                        chord_pitches.append(solfa_to_pitch[note_name])
                    else:
                        raise ValueError(
                            f"Note solfa inconnue dans accord: {note_name}"
                        )
                midi_sequence.append(('chord', chord_pitches))
            else:
                # Note simple
                if token in solfa_to_pitch:
                    midi_sequence.append(('note', solfa_to_pitch[token]))
                elif token == "---" or token == "silence":
                    midi_sequence.append(('rest', None))
                else:
                    raise ValueError(f"Note solfa inconnue: {token}")
        
        # Recréer le stream
        new_score = stream.Score()
        new_part = stream.Part()
        new_score.append(new_part)
        new_part.append(tempo.MetronomeMark(number=120))
        
        for item in midi_sequence:
            if item[0] == 'note':
                n = note.Note(item[1])
                n.quarterLength = 0.5
                new_part.append(n)
            elif item[0] == 'chord':
                c = chord.Chord(item[1])
                c.quarterLength = 1.0  # Durée plus longue pour les accords
                new_part.append(c)
            elif item[0] == 'rest':
                r = note.Rest()
                r.quarterLength = 0.5
                new_part.append(r)
        
        new_score.write('midi', fp=output_path)
        return output_path

    def create_melody_with_articulations(self, notes_with_durations, tempo_bpm=120):
        """
        Crée une mélodie avec durées et liaisons
        
        Args:
            notes_with_durations: Liste de dicts avec 'pitch', 'duration', 'has_tie'
            tempo_bpm: Tempo en BPM
        """
        from music21 import note, stream, tempo, tie
        
        new_score = stream.Score()
        new_part = stream.Part()
        new_score.append(new_part)
        new_part.append(tempo.MetronomeMark(number=tempo_bpm))
        
        previous_note = None
        
        for note_info in notes_with_durations:
            if note_info['type'] == 'rest':
                from music21.note import Rest
                r = Rest()
                r.quarterLength = note_info['duration']
                new_part.append(r)
                previous_note = None
            
            elif note_info['type'] == 'note':
                n = note.Note(note_info['pitch'])
                n.quarterLength = note_info['duration']
                
                # Gérer la liaison
                if note_info.get('has_tie', False) and previous_note:
                    # Créer une liaison entre previous_note et n
                    n.tie = tie.Tie('stop')
                    if previous_note.tie is None:
                        previous_note.tie = tie.Tie('start')
                
                new_part.append(n)
                previous_note = n
            
            elif note_info['type'] == 'chord':
                from music21 import chord
                c = chord.Chord(note_info['pitches'])
                c.quarterLength = note_info['duration']
                new_part.append(c)
                previous_note = None
        
        return new_score

    def parse_advanced_sequence(self, sequence_with_marks, output_path):
        """
        Parse une séquence avancée avec durées, silences et liaisons
        
        Format: "do/0.5 ré/1.0 --- mi/0.5 fa/0.5 ~ sol/1.0"
        """
        import re
        
        solfa_to_pitch = {
            "do": "C4", "do#": "C#4", "dob": "C-4",
            "ré": "D4", "ré#": "D#4", "réb": "D-4",
            "mi": "E4", "mi#": "E#4", "mib": "E-4",
            "fa": "F4", "fa#": "F#4", "fab": "F-4",
            "sol": "G4", "sol#": "G#4", "solb": "G-4",
            "la": "A4", "la#": "A#4", "lab": "A-4",
            "si": "B4", "si#": "B#4", "sib": "B-4"
        }
        
        # Tokeniser avec durées (format: note/durée)
        tokens = re.findall(
            r'(\w+(?:[,#]\w+)*)/?(\d*\.?\d*)?|~|---|_|rest',
            sequence_with_marks,
        )
        
        notes_info = []
        
        for match in tokens:
            if not match:
                continue
            
            token = match[0] if isinstance(match, tuple) else match
            
            if token == '~' or token == '-':
                # Symbole de liaison - marquer la note précédente
                if notes_info:
                    notes_info[-1]['has_tie'] = True
                continue
            
            elif token in ['---', '_', 'rest']:
                # Silence
                duration = float(match[1]) if len(match) > 1 and match[1] else 1.0
                notes_info.append({
                    'type': 'rest',
                    'duration': duration
                })
            
            elif '(' in token or ',' in token:
                # Accord
                duration = float(match[1]) if len(match) > 1 and match[1] else 1.0
                chord_notes = token.strip('()')
                note_names = (
                    chord_notes.split(',') if ',' in chord_notes else chord_notes.split()
                )
                
                pitches = []
                for note_name in note_names:
                    if note_name in solfa_to_pitch:
                        pitches.append(solfa_to_pitch[note_name])
                
                notes_info.append({
                    'type': 'chord',
                    'pitches': pitches,
                    'duration': duration
                })
            
            else:
                # Note simple
                duration = float(match[1]) if len(match) > 1 and match[1] else 1.0
                
                if token in solfa_to_pitch:
                    notes_info.append({
                        'type': 'note',
                        'pitch': solfa_to_pitch[token],
                        'duration': duration,
                        'has_tie': False
                    })
        
        # Créer le MIDI
        score = self.create_melody_with_articulations(notes_info)
        score.write('midi', fp=output_path)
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