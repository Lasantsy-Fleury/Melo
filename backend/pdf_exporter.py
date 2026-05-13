"""
Module d'export PDF pour partitions musicales
Utilise music21 pour générer une partition visuelle et la convertir en PDF
"""

import os
from music21 import stream, note, chord, tempo, meter
from music21.metadata import Metadata
from music21.converter import parse
import tempfile
import subprocess

class PDFExporter:
    """Générateur de partitions PDF à partir de séquences musicales"""
    
    def __init__(self):
        self.score = stream.Score()
        self.part = stream.Part()
        self.score.append(self.part)
        
        # Ajouter une clef (clé de sol par défaut)
        from music21 import clef
        self.part.append(clef.TrebleClef())
        
        # Ajouter une mesure (4/4 par défaut)
        self.part.append(meter.TimeSignature('4/4'))
    
    def create_sheet_music_from_solfa(self, solfa_sequence, title="Partition", composer="Utilisateur"):
        """
        Crée une partition complète à partir d'une séquence solfa
        
        Exemple: "do ré mi fa sol la si do"
        """
        solfa_to_pitch = {
            "do": "C4", "do#": "C#4", "dob": "C-4",
            "ré": "D4", "ré#": "D#4", "réb": "D-4",
            "mi": "E4", "mi#": "E#4", "mib": "E-4",
            "fa": "F4", "fa#": "F#4", "fab": "F-4",
            "sol": "G4", "sol#": "G#4", "solb": "G-4",
            "la": "A4", "la#": "A#4", "lab": "A-4",
            "si": "B4", "si#": "B#4", "sib": "B-4"
        }
        
        import re
        
        # Ajouter les métadonnées (manière compatible)
        self.score.metadata = Metadata()
        self.score.metadata.title = title
        self.score.metadata.composer = composer
        
        # Nettoyer et parser la séquence
        tokens = re.findall(r'\([^()]+\)|\S+', solfa_sequence)
        
        for token in tokens:
            if token.startswith('('):
                # Accord
                chord_notes = token.strip('()')
                note_names = chord_notes.split(',') if ',' in chord_notes else chord_notes.split()
                
                chord_pitches = []
                for note_name in note_names:
                    if note_name in solfa_to_pitch:
                        chord_pitches.append(solfa_to_pitch[note_name])
                
                if chord_pitches:
                    c = chord.Chord(chord_pitches)
                    c.quarterLength = 1.0
                    self.part.append(c)
            
            elif token == "---" or token == "_" or token == "rest":
                # Silence
                from music21.note import Rest
                r = Rest()
                r.quarterLength = 1.0
                self.part.append(r)
            
            else:
                # Note simple - gérer les durées si présentes (note/0.5)
                if '/' in token:
                    note_name, duration = token.split('/')
                    duration = float(duration)
                else:
                    note_name = token
                    duration = 1.0
                
                if note_name in solfa_to_pitch:
                    n = note.Note(solfa_to_pitch[note_name])
                    n.quarterLength = duration
                    self.part.append(n)
        
        return self.score
    
    def create_sheet_music_from_midi(self, midi_path, title="Partition MIDI"):
        """
        Crée une partition à partir d'un fichier MIDI
        """
        if not os.path.exists(midi_path):
            raise FileNotFoundError(f"Fichier MIDI non trouvé: {midi_path}")
        
        self.score = parse(midi_path)
        
        # Ajouter un titre
        self.score.insert(0, layout.TitleText(text=title))
        
        return self.score
    
    def export_to_png(self, output_path=None, dpi=300):
        """
        Exporte la partition en PNG (nécessite MuseScore ou LilyPond)
        """
        if output_path is None:
            output_path = tempfile.mktemp(suffix='.png')
        
        try:
            # Méthode 1: Utiliser music21 avec matplotlib
            from music21 import environment
            us = environment.UserSettings()
            us['music21Path'] = ''  # Utiliser les paramètres par défaut
            
            # Exporter en PNG via music21
            self.score.write('lily.png', fp=output_path)
            
            if os.path.exists(output_path):
                return output_path
            else:
                raise Exception("Génération PNG échouée")
                
        except Exception as e:
            # Méthode 2: Fallback - exporter en XML puis utiliser une alternative
            return self._export_as_image_fallback(output_path)
    
    def _export_as_image_fallback(self, output_path):
        """
        Méthode alternative : exporter en XML et suggérer d'utiliser MuseScore
        """
        xml_path = output_path.replace('.png', '.musicxml')
        self.score.write('musicxml', fp=xml_path)
        
        # Créer un message informatif
        return {
            "status": "partial",
            "message": "Pour générer une image/PDF, ouvrez ce fichier avec MuseScore (gratuit)",
            "musicxml_file": xml_path,
            "instruction": "Téléchargez MuseScore sur https://musescore.org/"
        }
    
    def export_to_pdf(self, output_path=None):
        """
        Exporte la partition en PDF (meilleur résultat avec MuseScore installé)
        """
        if output_path is None:
            output_path = tempfile.mktemp(suffix='.pdf')
        
        # Exporter d'abord en MusicXML
        xml_path = output_path.replace('.pdf', '.musicxml')
        self.score.write('musicxml', fp=xml_path)
        
        # Vérifier si MuseScore est installé
        if self._is_musescore_installed():
            return self._convert_xml_to_pdf_musescore(xml_path, output_path)
        else:
            # Retourner le fichier XML pour conversion manuelle
            return {
                "status": "manual",
                "message": "MuseScore non trouvé. Fichier MusicXML généré. Ouvrez-le avec MuseScore pour exporter en PDF.",
                "musicxml_file": xml_path,
                "download_url": f"/download/{os.path.basename(xml_path)}"
            }
    
    def _is_musescore_installed(self):
        """Vérifie si MuseScore est installé sur le système"""
        try:
            import shutil
            return shutil.which('musescore') is not None
        except:
            return False
    
    def _convert_xml_to_pdf_musescore(self, xml_path, pdf_path):
        """Convertit MusicXML en PDF avec MuseScore en ligne de commande"""
        try:
            result = subprocess.run(
                ['musescore', xml_path, '-o', pdf_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0 and os.path.exists(pdf_path):
                # Supprimer le fichier XML temporaire
                os.remove(xml_path)
                return {
                    "status": "success",
                    "message": "PDF généré avec succès !",
                    "pdf_file": pdf_path,
                    "download_url": f"/download/{os.path.basename(pdf_path)}"
                }
            else:
                raise Exception(result.stderr)
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Erreur conversion PDF: {str(e)}",
                "musicxml_file": xml_path
            }
    
    def export_to_musicxml(self, output_path):
        """
        Exporte au format MusicXML (standard pour les partitions)
        """
        self.score.write('musicxml', fp=output_path)
        return output_path


# Fonctions simplifiées pour l'API
def create_partition_from_solfa(solfa_sequence, title="Ma Partition"):
    """
    Crée une partition à partir d'une séquence solfa
    """
    exporter = PDFExporter()
    exporter.create_sheet_music_from_solfa(solfa_sequence, title=title)
    return exporter

def export_to_pdf_file(solfa_sequence, output_filename, title="Partition"):
    """
    Exporte une séquence solfa en PDF
    """
    exporter = PDFExporter()
    exporter.create_sheet_music_from_solfa(solfa_sequence, title=title)
    return exporter.export_to_pdf(output_filename)


if __name__ == "__main__":
    # Test
    print("=== Test export PDF ===")
    
    exporter = PDFExporter()
    exporter.create_sheet_music_from_solfa("do ré mi fa sol la si do", title="Gamme de Do")
    
    # Exporter en PDF
    result = exporter.export_to_pdf("test_partition.pdf")
    print(f"Résultat: {result}")