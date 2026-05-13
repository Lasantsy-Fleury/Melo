"""
Parser pour notation solfa (format chorale)
Supporte les formats comme:
- d : r m : f | s : l t : d'
- m : r d : - | s : - - : -
- Durées : . (point), : (deux points), - (trait)
"""

import re
from typing import List, Dict, Tuple

class SolfaParser:
    """
    Parse la notation solfa du fichier Solfa.png
    Format: 
    - d, r, m, f, s, l, t pour do, ré, mi, fa, sol, la, si
    - ' pour l'octave supérieure
    - , pour l'octave inférieure
    - : séparateur de temps
    - | séparateur de mesure
    - . prolongation
    - - silence
    """
    
    # Mapping solfa abrégé → nom complet
    SHORTHAND = {
        'd': 'do', 'r': 'ré', 'm': 'mi', 'f': 'fa',
        's': 'sol', 'l': 'la', 't': 'si',
        'd\'': 'do', 'r\'': 'ré', 'm\'': 'mi', 'f\'': 'fa',
        's\'': 'sol', 'l\'': 'la', 't\'': 'si',
        'd,': 'do', 'r,': 'ré', 'm,': 'mi', 'f,': 'fa',
        's,': 'sol', 'l,': 'la', 't,': 'si',
    }
    
    # Octave mapping
    OCTAVE_MAP = {
        ',,': 2,   # très grave
        ',': 3,    # grave
        '': 4,     # medium (do central)
        '\'': 5,   # aigu
        '\'\'': 6, # très aigu
    }
    
    def __init__(self):
        self.parsed_data = {
            'measures': [],
            'voices': {},
            'tempo': 120,
            'time_signature': '4/4'
        }
    
    def parse_line(self, line: str) -> List[Dict]:
        """
        Parse une ligne de notation solfa
        Exemple: "d : r m : f | s : l t : d'"
        
        Retourne: liste d'événements musicaux
        """
        events = []
        
        # Séparer les mesures par |
        measures = line.split('|')
        
        for measure_idx, measure in enumerate(measures):
            measure = measure.strip()
            if not measure:
                continue
            
            # Séparer les temps par :
            beats = measure.split(':')
            
            for beat_idx, beat in enumerate(beats):
                beat = beat.strip()
                if not beat:
                    continue
                
                # Extraire les notes (séparées par espaces)
                notes_str = beat.split()
                
                for note_str in notes_str:
                    if note_str == '-':
                        # Silence
                        events.append({
                            'type': 'rest',
                            'duration': 0.5,
                            'solfa': '---'
                        })
                    else:
                        # Note
                        note_info = self._parse_note(note_str)
                        events.append({
                            'type': 'note',
                            'duration': 0.5,
                            'solfa': note_info['solfa'],
                            'pitch': note_info['pitch'],
                            'octave': note_info['octave']
                        })
                
                # Ajouter une petite pause entre les beats
                if beat_idx < len(beats) - 1:
                    events.append({
                        'type': 'beat_separator',
                        'duration': 0
                    })
            
            # Ajouter une barre de mesure
            if measure_idx < len(measures) - 1:
                events.append({
                    'type': 'barline',
                    'duration': 0
                })
        
        return events
    
    def _parse_note(self, note_str: str) -> Dict:
        """
        Parse une note individuelle
        Exemples: d, d', d,, r, m', f,
        """
        # Extraire l'octave
        octave_marker = ''
        if "''" in note_str:
            octave_marker = "''"
            base_note = note_str.replace("''", "")
        elif "'" in note_str:
            octave_marker = "'"
            base_note = note_str.replace("'", "")
        elif ",," in note_str:
            octave_marker = ",,"
            base_note = note_str.replace(",,", "")
        elif "," in note_str:
            octave_marker = ","
            base_note = note_str.replace(",", "")
        else:
            base_note = note_str
        
        # Déterminer l'octave
        octave = self.OCTAVE_MAP.get(octave_marker, 4)
        
        # Obtenir le nom complet de la note
        full_note = self.SHORTHAND.get(note_str, base_note)
        
        # Mapping vers la hauteur MIDI
        pitch_map = {
            'do': 'C', 'ré': 'D', 'mi': 'E', 'fa': 'F',
            'sol': 'G', 'la': 'A', 'si': 'B'
        }
        pitch_class = pitch_map.get(full_note, 'C')
        
        return {
            'solfa': full_note,
            'pitch': f"{pitch_class}{octave}",
            'octave': octave,
            'base_note': base_note
        }
    
    def parse_multi_voice(self, lines: List[str]) -> Dict:
        """
        Parse plusieurs voix (Soprano, Alto, Tenor, Bass)
        """
        voices = {}
        current_voice = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Détecter les noms de voix
            if line.lower() in ['soprano', 'alto', 'tenor', 'bass', 's.', 'a.', 't.', 'b.']:
                current_voice = line.lower().replace('.', '')
                voices[current_voice] = []
            elif current_voice:
                # Ligne de notation
                events = self.parse_line(line)
                voices[current_voice].extend(events)
        
        return voices
    
    def convert_to_music21(self, parsed_events: List[Dict]):
        """
        Convertit les événements parsés en objet music21
        """
        from music21 import stream, note, chord, tempo, meter
        
        score = stream.Score()
        part = stream.Part()
        score.append(part)
        
        # Tempo par défaut
        part.append(tempo.MetronomeMark(number=120))
        part.append(meter.TimeSignature('4/4'))
        
        for event in parsed_events:
            if event['type'] == 'note':
                n = note.Note(event['pitch'])
                n.quarterLength = event['duration']
                part.append(n)
            elif event['type'] == 'rest':
                r = note.Rest()
                r.quarterLength = event['duration']
                part.append(r)
        
        return score
    
    def to_midi(self, parsed_events: List[Dict], output_path: str):
        """
        Convertit directement en MIDI
        """
        score = self.convert_to_music21(parsed_events)
        score.write('midi', fp=output_path)
        return output_path


# Fonction pour parser le fichier Solfa.png directement
def parse_solfa_file(file_path: str) -> Dict:
    """
    Parse un fichier contenant la notation solfa
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    parser = SolfaParser()
    
    # Extraire les lignes de notation (celles qui contiennent d, r, m, etc.)
    notation_lines = []
    for line in lines:
        line = line.strip()
        if re.search(r'[drmfslt][,:|\']?', line):
            notation_lines.append(line)
    
    return parser.parse_multi_voice(notation_lines)


if __name__ == "__main__":
    print("=== Test SolfaParser ===")
    
    parser = SolfaParser()
    
    # Test ligne simple
    test_line = "d : r m : f | s : l t : d'"
    print(f"Input: {test_line}")
    result = parser.parse_line(test_line)
    print(f"Output: {len(result)} events")
    for event in result[:5]:
        print(f"  {event}")
    
    print("\n SolfaParser prêt !")