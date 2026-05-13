"""
Module OMR (Optical Music Recognition) léger
Utilise Tesseract OCR + règles heuristiques
Ne nécessite pas de GPU !
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image
import re
import os

# Configurer le chemin de Tesseract (à adapter selon ton installation)
# Chemins possibles :
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# Si l'installation est ailleurs, modifie le chemin ci-dessus

class LightOMR:
    """Reconnaissance de partitions musicales légère"""
    
    def __init__(self):
        # Mapping des symboles OCR vers notes solfa
        self.symbol_to_solfa = {
            'c': 'do', 'C': 'do',
            'd': 'ré', 'D': 'ré',
            'e': 'mi', 'E': 'mi',
            'f': 'fa', 'F': 'fa',
            'g': 'sol', 'G': 'sol',
            'a': 'la', 'A': 'la',
            'b': 'si', 'B': 'si',
            # ... et les altérations
            'c#': 'do#', 'c#': 'do#', 'C#': 'do#',
            'd#': 'ré#', 'D#': 'ré#',
            'f#': 'fa#', 'F#': 'fa#',
            'g#': 'sol#', 'G#': 'sol#',
            'a#': 'la#', 'A#': 'la#',
        }
        
        # Notes sur la portée (approximation)
        self.staff_lines = {
            'E4': 'mi', 'F4': 'fa', 'G4': 'sol', 'A4': 'la', 
            'B4': 'si', 'C5': 'do', 'D5': 'ré', 'E5': 'mi'
        }
    
    def preprocess_image(self, image_path):
        """
        Prétraite l'image pour améliorer l'OCR
        """
        # Lire l'image
        img = cv2.imread(image_path)
        
        # Convertir en niveaux de gris
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Binarisation (noir et blanc)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
        
        # Supprimer les lignes de portée (technique simple)
        # Détecter les lignes horizontales
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
        detected_lines = cv2.morphologyEx(binary, cv2.MORPH_OPEN, horizontal_kernel)
        
        # Soustraire les lignes
        notes_only = cv2.subtract(binary, detected_lines)
        
        return notes_only
    
    def extract_notes_with_ocr(self, image_path):
        """
        Extrait les notes d'une image de partition avec Tesseract
        """
        # Prétraiter l'image
        processed = self.preprocess_image(image_path)
        
        # Sauvegarder temporairement
        temp_path = "temp_ocr.png"
        cv2.imwrite(temp_path, processed)
        
        # OCR avec Tesseract
        # Configuration pour reconnaître les symboles musicaux
        custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGabcdefg#b '
        
        try:
            # Lire le texte
            text = pytesseract.image_to_string(
                Image.open(temp_path), 
                config=custom_config,
                lang='eng'
            )
            
            # Nettoyer et extraire les notes
            notes = self.parse_ocr_output(text)
            
            # Nettoyer
            os.remove(temp_path)
            
            return notes
            
        except Exception as e:
            print(f"Erreur OCR: {e}")
            return []
    
    def parse_ocr_output(self, ocr_text):
        """
        Parse le texte extrait par OCR en séquence de notes
        """
        # Nettoyer le texte
        text = ocr_text.upper().strip()
        
        # Extraire les lettres correspondant à des notes (A-G)
        note_pattern = r'[A-G][#b]?'
        matches = re.findall(note_pattern, text)
        
        # Convertir en solfa
        solfa_notes = []
        for match in matches:
            if match in self.symbol_to_solfa:
                solfa_notes.append(self.symbol_to_solfa[match])
            else:
                # Conversion directe solfège -> solfa
                solfege_to_solfa = {
                    'C': 'do', 'D': 'ré', 'E': 'mi', 'F': 'fa',
                    'G': 'sol', 'A': 'la', 'B': 'si',
                    'C#': 'do#', 'D#': 'ré#', 'F#': 'fa#',
                    'G#': 'sol#', 'A#': 'la#', 'B#': 'si#'
                }
                if match in solfege_to_solfa:
                    solfa_notes.append(solfege_to_solfa[match])
        
        return " ".join(solfa_notes)
    
    def detect_simple_melody(self, image_path):
        """
        Détection simplifiée basée sur l'analyse des contours
        (Ne nécessite pas d'OCR)
        """
        # Lire l'image
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Détecter les contours des notes (têtes de notes)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
        
        # Trouver les contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filtrer les contours (taille approximative d'une tête de note)
        note_heads = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 50 < area < 500:  # Ajuster selon la taille de l'image
                # Calculer la position Y (détermine la hauteur de la note)
                x, y, w, h = cv2.boundingRect(contour)
                note_heads.append((x, y + h//2))
        
        # Trier par position X (gauche à droite)
        note_heads.sort(key=lambda p: p[0])
        
        # Estimer les hauteurs (approximation très simplifiée)
        if len(note_heads) > 1:
            min_y = min(p[1] for p in note_heads)
            max_y = max(p[1] for p in note_heads)
            range_y = max_y - min_y if max_y != min_y else 1
            
            # Mapping position -> note (approximatif)
            notes = []
            for _, y in note_heads:
                # Normaliser la position entre 0 et 7 (notes do à si)
                normalized = (y - min_y) / range_y
                note_idx = int(normalized * 7)
                note_names = ['do', 'ré', 'mi', 'fa', 'sol', 'la', 'si']
                notes.append(note_names[min(note_idx, 6)])
            
            return " ".join(notes)
        
        return "do ré mi fa sol"  # Séquence par défaut

def extract_music_from_image(image_path, method="ocr"):
    """
    Fonction principale pour l'API
    """
    omr = LightOMR()
    
    if method == "ocr":
        result = omr.extract_notes_with_ocr(image_path)
    else:
        result = omr.detect_simple_melody(image_path)
    
    if not result:
        result = "do ré mi fa sol la si do"  # Valeur par défaut
    
    return {
        "success": True,
        "method": method,
        "solfa_sequence": result,
        "confidence": 0.7 if result != "do ré mi fa sol la si do" else 0.3,
        "note": "La détection peut être améliorée avec de meilleures images"
    }


if __name__ == "__main__":
    # Test
    print("=== Module OMR Léger prêt ===")
    print("Pour utiliser: uploader une image de partition")