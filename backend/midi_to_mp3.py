"""
Module pour convertir des fichiers MIDI en MP3
Utilise FluidSynth avec un SoundFont
"""

import os
import subprocess
import sys

class MidiToMp3Converter:
    """Convertisseur MIDI vers MP3"""
    
    def __init__(self, soundfont_path=None):
        """
        Initialise le convertisseur avec un SoundFont
        
        Args:
            soundfont_path: Chemin vers le fichier .sf2 SoundFont
        """
        if soundfont_path is None:
            # Chercher automatiquement un SoundFont
            soundfont_path = self._find_soundfont()
        
        self.soundfont_path = soundfont_path
        self.fluidsynth_available = self._check_fluidsynth()
    
    def _find_soundfont(self):
        """Cherche un fichier SoundFont dans les dossiers communs"""
        possible_paths = [
            os.path.join("soundfonts", "GeneralUser GS v1.471.sf2"),
            os.path.join("soundfonts", "TimGM6mb.sf2"),
            os.path.join("soundfonts", "FluidR3_GM.sf2"),
            "C:\\Program Files\\FluidSynth\\share\\soundfonts\\default.sf2"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def _check_fluidsynth(self):
        """Vérifie si FluidSynth est installé"""
        try:
            # Vérifier si fluidsynth est dans le PATH
            result = subprocess.run(
                ["fluidsynth", "--version"],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except FileNotFoundError:
            return False
    
    def convert_midi_to_mp3(self, midi_path, output_mp3_path, soundfont_path=None):
        """
        Convertit un fichier MIDI en MP3
        
        Args:
            midi_path: Chemin du fichier MIDI source
            output_mp3_path: Chemin du fichier MP3 de sortie
            soundfont_path: Chemin du SoundFont (optionnel)
        
        Returns:
            dict: Résultat de la conversion
        """
        if not os.path.exists(midi_path):
            return {
                "success": False,
                "error": f"Fichier MIDI non trouvé: {midi_path}"
            }
        
        sf_path = soundfont_path or self.soundfont_path
        
        if not sf_path:
            return {
                "success": False,
                "error": "SoundFont non trouvé. Télécharge un fichier .sf2 dans le dossier soundfonts/"
            }
        
        if not self.fluidsynth_available:
            return {
                "success": False,
                "error": "FluidSynth non installé. Installe-le avec: pip install pyfluidsynth"
            }
        
        try:
            # Utiliser pyfluidsynth si disponible, sinon subprocess
            try:
                import fluidsynth
                return self._convert_with_pyfluidsynth(midi_path, output_mp3_path, sf_path)
            except ImportError:
                return self._convert_with_subprocess(midi_path, output_mp3_path, sf_path)
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur lors de la conversion: {str(e)}"
            }
    
    def _convert_with_pyfluidsynth(self, midi_path, output_mp3_path, soundfont_path):
        """Conversion avec pyfluidsynth"""
        try:
            import fluidsynth
            
            # Initialiser FluidSynth
            fs = fluidsynth.Synth()
            fs.start(driver="file", filename=output_mp3_path)
            
            # Charger le SoundFont
            sfid = fs.sfload(soundfont_path)
            fs.program_select(0, sfid, 0, 0)
            
            # Jouer le fichier MIDI
            # Note: pyfluidsynth ne joue pas directement les fichiers MIDI
            # On utilise plutôt subprocess pour cette fonctionnalité
            return self._convert_with_subprocess(midi_path, output_mp3_path, soundfont_path)
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur pyfluidsynth: {str(e)}"
            }
    
    def _convert_with_subprocess(self, midi_path, output_mp3_path, soundfont_path):
        """Conversion avec subprocess (commande fluidsynth externe)"""
        try:
            # Commande fluidsynth pour convertir MIDI en WAV
            wav_path = output_mp3_path.replace('.mp3', '.wav')
            
            cmd = [
                "fluidsynth",
                "-ni",  # No sound, no shell
                soundfont_path,
                midi_path,
                "-F", wav_path,  # Output WAV
                "-r", "44100"  # Sample rate
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                return {
                    "success": False,
                    "error": f"FluidSynth error: {result.stderr}"
                }
            
            # Convertir WAV en MP3 (nécessite ffmpeg)
            return self._convert_wav_to_mp3(wav_path, output_mp3_path)
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur subprocess: {str(e)}"
            }
    
    def _convert_wav_to_mp3(self, wav_path, mp3_path):
        """Convertit WAV en MP3 avec ffmpeg"""
        try:
            # Vérifier si ffmpeg est disponible
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True
            )
            
            if result.returncode != 0:
                # Pas de ffmpeg, on garde le WAV
                return {
                    "success": True,
                    "message": "Conversion MIDI->WAV réussie (MP3 nécessite ffmpeg)",
                    "output_file": wav_path,
                    "format": "wav"
                }
            
            # Convertir WAV -> MP3
            cmd = [
                "ffmpeg",
                "-i", wav_path,
                "-b:a", "192k",  # Bitrate
                mp3_path,
                "-y"  # Overwrite
            ]
            
            result = subprocess.run(cmd, capture_output=True)
            
            if result.returncode == 0:
                # Supprimer le fichier WAV temporaire
                if os.path.exists(wav_path):
                    os.remove(wav_path)
                
                return {
                    "success": True,
                    "message": "Conversion MIDI -> MP3 réussie !",
                    "output_file": mp3_path,
                    "format": "mp3"
                }
            else:
                return {
                    "success": True,
                    "message": "Conversion MIDI->WAV réussie (erreur MP3, garde le WAV)",
                    "output_file": wav_path,
                    "format": "wav"
                }
                
        except FileNotFoundError:
            return {
                "success": True,
                "message": "Conversion MIDI->WAV réussie (ffmpeg non installé pour MP3)",
                "output_file": wav_path,
                "format": "wav"
            }

# Version simplifiée pour l'API
def convert_midi_file_to_mp3(midi_filename, output_filename=None):
    """
    Fonction simplifiée pour l'API
    
    Args:
        midi_filename: Nom du fichier MIDI dans midi_outputs/
        output_filename: Nom du fichier MP3 (optionnel)
    
    Returns:
        dict: Résultat de la conversion
    """
    midi_path = os.path.join("midi_outputs", midi_filename)
    
    if not os.path.exists(midi_path):
        return {
            "success": False,
            "error": f"Fichier MIDI non trouvé: {midi_filename}"
        }
    
    if output_filename is None:
        output_filename = midi_filename.replace('.mid', '.mp3')
    
    output_path = os.path.join("outputs", output_filename)
    
    converter = MidiToMp3Converter()
    result = converter.convert_midi_to_mp3(midi_path, output_path)
    
    return result

if __name__ == "__main__":
    # Test
    print("=== Test convertisseur MIDI -> MP3 ===")
    converter = MidiToMp3Converter()
    print(f"SoundFont trouvé: {converter.soundfont_path}")
    print(f"FluidSynth disponible: {converter.fluidsynth_available}")