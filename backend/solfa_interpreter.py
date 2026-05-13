"""
Interprète la notation solfa extraite par OCR
Convertit les chaînes comme "dtrft t's" en séquences de notes exploitables
"""

import re
from typing import List, Dict, Tuple

class SolfaInterpreter:
    """
    Interprète et normalise la notation solfa brute
    """
    
    # Mapping des caractères solfa
    SOLFA_MAP = {
        'd': 'do', 'r': 'ré', 'm': 'mi', 'f': 'fa',
        's': 'sol', 'l': 'la', 't': 'si',
        'D': 'do', 'R': 'ré', 'M': 'mi', 'F': 'fa',
        'S': 'sol', 'L': 'la', 'T': 'si'
    }
    
    # Octave markers
    OCTAVE_MAP = {
        ',': -1,   # une octave en dessous
        "'": +1,   # une octave au dessus
        ',,': -2,
        "''": +2
    }
    
    def __init__(self):
        self.parsed_notes = []
    
    def normalize_line(self, raw_line: str) -> str:
        """
        Normalise une ligne brute de notation solfa
        Exemple: "dtrft t's" -> "do ti ré fa ti ti si"
        """
        # Nettoyer la ligne
        cleaned = raw_line.strip().lower()
        
        # Remplacer les séquences de notes
        result = []
        i = 0
        while i < len(cleaned):
            char = cleaned[i]
            
            # Vérifier l'octave ( , ou ' )
            octave = ''
            if i + 1 < len(cleaned) and cleaned[i+1] in ",'":
                octave = cleaned[i+1]
                i += 1
            
            if char in self.SOLFA_MAP:
                note = self.SOLFA_MAP[char]
                if octave:
                    note += octave
                result.append(note)
            elif char == ' ':
                result.append(' ')
            elif char == '|':
                result.append(' | ')
            elif char == ':':
                result.append(' : ')
            elif char == '-':
                result.append(' --- ')
            
            i += 1
        
        return ' '.join(result)
    
    def parse_to_notes(self, solfa_sequence: str) -> List[Dict]:
        """
        Convertit une séquence solfa en liste de notes avec métadonnées
        """
        notes = []
        
        # Séparer par espaces
        tokens = solfa_sequence.split()
        
        for token in tokens:
            if token == '|':
                notes.append({'type': 'barline', 'value': '|'})
            elif token == ':':
                notes.append({'type': 'separator', 'value': ':'})
            elif token == '---':
                notes.append({'type': 'rest', 'value': '---', 'duration': 1.0})
            else:
                # Extraire la note et l'octave
                note_name = token[0] if len(token) > 0 else ''
                octave = token[1] if len(token) > 1 and token[1] in ",'" else ''
                
                if note_name in self.SOLFA_MAP:
                    full_note = self.SOLFA_MAP[note_name]
                    notes.append({
                        'type': 'note',
                        'solfa': full_note,
                        'abbr': note_name,
                        'octave_mark': octave,
                        'duration': 0.5  # durée par défaut
                    })
        
        return notes
    
    def detect_structure(self, raw_lines: List[str]) -> Dict:
        """
        Détecte la structure musicale (mesures, temps, répétitions)
        """
        structure = {
            'voices': {},
            'total_measures': 0,
            'time_signature': '4/4',
            'tempo': 120
        }
        
        all_notes = []
        
        for line in raw_lines:
            normalized = self.normalize_line(line)
            notes = self.parse_to_notes(normalized)
            all_notes.extend(notes)
        
        # Compter les mesures
        measure_count = len([n for n in all_notes if n.get('type') == 'barline'])
        structure['total_measures'] = measure_count + 1
        
        # Extraire les notes uniques
        unique_notes = set()
        for note in all_notes:
            if note.get('type') == 'note':
                unique_notes.add(note['solfa'])
        
        structure['notes_present'] = sorted(list(unique_notes))
        structure['total_notes'] = len([n for n in all_notes if n.get('type') == 'note'])
        
        return structure
    
    def to_music_sequence(self, raw_lines: List[str]) -> str:
        """
        Convertit les lignes brutes en une séquence musicale standardisée
        """
        sequences = []
        
        for line in raw_lines:
            # Normaliser la ligne
            normalized = self.normalize_line(line)
            
            # Ajouter des séparateurs de mesure si manquants
            if '|' not in normalized and len(normalized) > 10:
                # Ajouter une barre de mesure tous les 8-10 tokens
                tokens = normalized.split()
                for i in range(8, len(tokens), 8):
                    tokens.insert(i, '|')
                normalized = ' '.join(tokens)
            
            sequences.append(normalized)
        
        return ' | '.join(sequences)
    
    def generate_midi_from_lines(self, raw_lines: List[str], output_path: str):
        """
        Génère un fichier MIDI à partir des lignes de notation solfa
        """
        from music21 import stream, note, tempo, meter
        
        # Convertir en séquence
        music_sequence = self.to_music_sequence(raw_lines)
        parsed_notes = self.parse_to_notes(music_sequence)
        
        # Créer la partition
        score = stream.Score()
        part = stream.Part()
        score.append(part)
        
        # Ajouter tempo et signature
        part.append(tempo.MetronomeMark(number=120))
        part.append(meter.TimeSignature('4/4'))
        
        # Mapping solfa -> hauteur MIDI
        solfa_to_midi = {
            'do': 'C4', 'ré': 'D4', 'mi': 'E4', 'fa': 'F4',
            'sol': 'G4', 'la': 'A4', 'si': 'B4',
            'do\'': 'C5', 'ré\'': 'D5', 'mi\'': 'E5', 'fa\'': 'F5',
            'sol\'': 'G5', 'la\'': 'A5', 'si\'': 'B5',
            'do,': 'C3', 'ré,': 'D3', 'mi,': 'E3', 'fa,': 'F3',
            'sol,': 'G3', 'la,': 'A3', 'si,': 'B3'
        }
        
        for note_info in parsed_notes:
            if note_info['type'] == 'note':
                note_name = note_info['solfa']
                if note_info.get('octave_mark'):
                    note_name += note_info['octave_mark']
                
                if note_name in solfa_to_midi:
                    n = note.Note(solfa_to_midi[note_name])
                    n.quarterLength = note_info['duration']
                    part.append(n)
            
            elif note_info['type'] == 'rest':
                r = note.Rest()
                r.quarterLength = 1.0
                part.append(r)
        
        # Exporter MIDI
        score.write('midi', fp=output_path)
        return output_path


def interpret_solfa_lines(raw_lines: List[str]) -> Dict:
    """
    Fonction principale pour interpréter les lignes solfa extraites
    """
    interpreter = SolfaInterpreter()
    
    # Normaliser toutes les lignes
    normalized_lines = []
    for line in raw_lines:
        normalized = interpreter.normalize_line(line)
        normalized_lines.append(normalized)
    
    # Détecter la structure
    structure = interpreter.detect_structure(raw_lines)
    
    # Générer la séquence musicale
    music_sequence = interpreter.to_music_sequence(raw_lines)
    
    return {
        "success": True,
        "raw_lines": raw_lines,
        "normalized_lines": normalized_lines,
        "music_sequence": music_sequence,
        "structure": structure
    }


if __name__ == "__main__":
    print("=== Test SolfaInterpreter ===\n")
    
    # Données extraites par l'OCR
    extracted_lines = [
        "dtrft t's",
        "rmls ss fl rmm dr rr sldtl lmmm| dr drmm: rd ts dd lddtd| dr mls sr rs t: ffm. mmm, rl: dd dls ld tdd tdr rtm:m fs dd tmsm. |r ls ld dd rls sr ss rd dr dm ss dm ds,",
        "dtrft t's",
        "rmls ss fl rmm dr rr sldtl lmmm| dr drmm: rd ts dd lddtd| dr mls sr rs t: ffm. mmm, rl: dd dls ld tdd tdr rtm:m fs dd tmsm. |r ls ld dd rls sr ss rd dr dm ss dm ds,",
        "tr, tm ds tt srm rd ms fdrs.",
        "drt rst mm ts mf fdr"
    ]
    
    result = interpret_solfa_lines(extracted_lines)
    
    print(f" Succès: {result['success']}")
    print(f"\n Lignes normalisées:")
    for i, line in enumerate(result['normalized_lines'][:3], 1):
        print(f"   {i}. {line[:100]}...")
    
    print(f"\n Structure détectée:")
    print(f"   - Mesures: {result['structure']['total_measures']}")
    print(f"   - Notes totales: {result['structure']['total_notes']}")
    print(f"   - Notes présentes: {result['structure']['notes_present']}")
    
    print(f"\n🎵 Séquence musicale:")
    print(f"   {result['music_sequence'][:200]}...")
    
    print("\n SolfaInterpreter prêt !")