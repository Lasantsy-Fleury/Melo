"""
Pipeline complet : Image de partition → Solfa → MIDI → MP3
Assemble tous les modules :
- solfa_ocr.py : extraction OCR
- solfa_interpreter.py : normalisation
- solfa_parser.py : parsing musical
- midi_to_mp3.py : conversion audio
"""

import os
import sys
import uuid
from typing import Dict, List, Optional

# Imports des modules
from solfa_ocr import extract_solfa_from_image
from solfa_interpreter import interpret_solfa_lines, SolfaInterpreter
from solfa_parser import SolfaParser

class MusicPipeline:
    """
    Pipeline complet de traitement de partitions musicales
    """
    
    def __init__(self):
        self.ocr = None
        self.interpreter = SolfaInterpreter()
        self.parser = SolfaParser()
        self.temp_files = []
    
    def process_image(self, image_path: str, output_format: str = "all") -> Dict:
        """
        Traite une image de partition et génère les formats demandés
        
        Args:
            image_path: Chemin de l'image (PNG, JPG, SVG)
            output_format: "solfa", "midi", "mp3", ou "all"
        
        Returns:
            Dictionnaire avec les résultats
        """
        result = {
            "success": False,
            "image_path": image_path,
            "formats_generated": []
        }
        
        # Étape 1: OCR - Extraire les lignes solfa
        print("📸 Étape 1/4: OCR musical...")
        ocr_result = extract_solfa_from_image(image_path)
        
        if not ocr_result.get("success"):
            result["error"] = f"OCR échoué: {ocr_result.get('error')}"
            return result
        
        raw_lines = ocr_result.get("solfa_lines", [])
        if not raw_lines:
            result["error"] = "Aucune notation solfa détectée"
            return result
        
        print(f"    {len(raw_lines)} lignes extraites")
        
        # Étape 2: Interpréter les lignes
        print("🎵 Étape 2/4: Interprétation solfa...")
        interpreted = interpret_solfa_lines(raw_lines)
        
        if not interpreted.get("success"):
            result["error"] = "Interprétation échouée"
            return result
        
        music_sequence = interpreted.get("music_sequence", "")
        structure = interpreted.get("structure", {})
        
        print(f"    {structure.get('total_notes', 0)} notes identifiées")
        print(f"    {structure.get('total_measures', 0)} mesures détectées")
        
        result["solfa_sequence"] = music_sequence
        result["structure"] = structure
        result["raw_lines"] = raw_lines
        
        # Étape 3: Générer MIDI
        if output_format in ["midi", "all", "mp3"]:
            print(" Étape 3/4: Génération MIDI...")
            midi_path = self._generate_midi(raw_lines)
            if midi_path:
                result["midi_file"] = midi_path
                result["formats_generated"].append("midi")
                print(f"    MIDI: {midi_path}")
        
        # Étape 4: Générer MP3
        if output_format in ["mp3", "all"]:
            print(" Étape 4/4: Génération MP3...")
            if result.get("midi_file"):
                mp3_path = self._generate_mp3(result["midi_file"])
                if mp3_path:
                    result["mp3_file"] = mp3_path
                    result["formats_generated"].append("mp3")
                    print(f"    MP3: {mp3_path}")
            else:
                print("    Génération MIDI d'abord")
        
        result["success"] = True
        result["output_formats"] = output_format
        
        return result
    
    def _generate_midi(self, raw_lines: List[str]) -> Optional[str]:
        """Génère un fichier MIDI à partir des lignes solfa"""
        try:
            # Utiliser un chemin absolu dans le dossier outputs
            output_path = f"output_{uuid.uuid4().hex[:8]}.mid"
            full_path = os.path.abspath(os.path.join("outputs", output_path))
        
            # S'assurer que le dossier outputs existe
            os.makedirs("outputs", exist_ok=True)
        
            # Utiliser l'interpréteur pour générer le MIDI
            self.interpreter.generate_midi_from_lines(raw_lines, full_path)
        
            self.temp_files.append(full_path)
        
            # Retourner uniquement le nom du fichier pour l'URL
            return output_path  # Retourne le nom, pas le chemin complet
        
        except Exception as e:
            print(f"    Erreur MIDI: {e}")
            return None
    
    def _generate_mp3(self, midi_path: str) -> Optional[str]:
        """Convertit un fichier MIDI en MP3"""
        try:
            from midi_to_mp3 import convert_midi_file_to_mp3
            
            output_path = midi_path.replace('.mid', '.mp3')
            result = convert_midi_file_to_mp3(
                os.path.basename(midi_path),
                output_path
            )
            
            if result.get("success"):
                self.temp_files.append(output_path)
                return output_path
            else:
                print(f"    {result.get('message', 'Conversion partielle')}")
                # Retourner le chemin même si ce n'est qu'un WAV
                return result.get("output_file")
                
        except Exception as e:
            print(f"    Erreur MP3: {e}")
            return None
    
    def cleanup(self):
        """Nettoie les fichiers temporaires"""
        for file_path in self.temp_files:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass


# Fonction unique pour l'API
def process_partition_to_music(
    image_path: str, 
    output_format: str = "all",
    download_base_url: str = "http://127.0.0.1:8000"
) -> Dict:
    """Traite une partition et retourne les URLs de téléchargement"""
    pipeline = MusicPipeline()
    
    try:
        result = pipeline.process_image(image_path, output_format)
        
        if result["success"]:
            response = {
                "success": True,
                "solfa_sequence": result.get("solfa_sequence", "")[:500],
                "structure": result.get("structure", {}),
                "formats": result["formats_generated"]
            }
            
            # Ajouter les URLs de téléchargement - utiliser seulement le nom
            if "midi" in result["formats_generated"]:
                midi_filename = result.get("midi_file")  # Déjà juste le nom
                if midi_filename:
                    response["midi_url"] = f"{download_base_url}/download/{midi_filename}"
                    response["midi_file"] = midi_filename
            
            if "mp3" in result["formats_generated"]:
                mp3_filename = os.path.basename(result.get("mp3_file", ""))
                if mp3_filename:
                    response["mp3_url"] = f"{download_base_url}/download/{mp3_filename}"
            
            return response
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    finally:
        pass


# Test en ligne de commande
if __name__ == "__main__":
    print("=" * 60)
    print("🎵 PIPELINE COMPLET - Partition vers MP3")
    print("=" * 60)
    print()
    
    # Chemin du fichier de test
    test_image = "../Solfa.png"  # Ajuster selon le chemin
    
    if os.path.exists(test_image):
        result = process_partition_to_music(test_image, output_format="midi")
        
        if result["success"]:
            print("\n PIPELINE RÉUSSI !")
            print(f"\n Structure détectée:")
            print(f"   - Mesures: {result['structure'].get('total_measures', 0)}")
            print(f"   - Notes: {result['structure'].get('total_notes', 0)}")
            print(f"\n🎵 Extrait Solfa:")
            print(f"   {result['solfa_sequence'][:200]}...")
            
            if result.get("midi_url"):
                print(f"\n MIDI disponible: {result['midi_url']}")
            if result.get("mp3_url"):
                print(f"\n MP3 disponible: {result['mp3_url']}")
        else:
            print(f"\n❌ Erreur: {result.get('error')}")
    else:
        print(f" Fichier de test non trouvé: {test_image}")
        print("Placez Solfa.png dans le dossier parent ou ajustez le chemin")
    
    print("\n" + "=" * 60)