"""
Module OCR spécialisé pour la notation solfa - Version améliorée
Filtre strictement les lignes de notation musicale
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image
import re
from typing import List, Dict, Tuple

# Configurer Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class SolfaOCR:
    """OCR spécialisé pour la notation solfa - Version améliorée"""
    
    def __init__(self):
        # Notation solfa valide (caractères autorisés)
        self.solfa_pattern = re.compile(
            r'^[\s]*[drmfslt][\s]*[:|]?[\s]*[drmfslt\':,| -]*$',
            re.IGNORECASE
        )
        
        # Mots exclus (ne sont PAS de la notation solfa)
        self.excluded_words = [
            'fa', 'mami', 'nay', 'tia', 'lay', 'zana', 'dria', 'mani',
            'velona', 'miainoa', 'anio', 'ingao', 'hira', 'soanao',
            'hanandratra', 'kristy', 'mpamonjy', 'fanahinao', 'venteso',
            'mafy', 'fiderana', 'lehibe', 'avotrao', 'tompo', 'soa',
            'feno', 'fitiavana', 'isaorana', 'madio', 'masina', 'nandao',
            'fiandriananao', 'nidina', 'hanasoa', 'anay', 'soa', 'ny'
        ]
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Prétraite l'image pour l'OCR"""
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Impossible de lire l'image: {image_path}")
        
        # Convertir en niveaux de gris
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Agrandir l'image pour meilleure reconnaissance
        height, width = gray.shape
        if height < 1000:
            scale = 2
            new_width = int(width * scale)
            new_height = int(height * scale)
            gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        # Amélioration du contraste
        gray = cv2.equalizeHist(gray)
        
        # Binarisation
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return binary
    
    def extract_solfa_lines(self, image_path: str) -> List[str]:
        """Extrait UNIQUEMENT les lignes de notation solfa"""
        processed = self.preprocess_image(image_path)
        
        # Configuration OCR spéciale
        custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist="d r m f s l t D R M F S L T : | . , \' - 1 2 3 4 5"'
        
        # Extraire tout le texte
        text = pytesseract.image_to_string(
            processed, 
            config=custom_config,
            lang='eng'
        )
        
        lines = text.split('\n')
        solfa_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Nettoyer la ligne
            cleaned = self._clean_line(line)
            
            # Vérifier si c'est une ligne de notation solfa valide
            if self._is_valid_solfa_line(cleaned):
                normalized = self._normalize_solfa(cleaned)
                solfa_lines.append(normalized)
        
        return solfa_lines
    
    def _clean_line(self, line: str) -> str:
        """Nettoie une ligne des caractères indésirables"""
        # Garder seulement les caractères de notation solfa
        allowed = set('drmfslt:|-.,\' 12345')
        cleaned = ''.join(c for c in line.lower() if c in allowed)
        
        # Supprimer les mots exclus
        for word in self.excluded_words:
            cleaned = cleaned.replace(word, '')
        
        # Supprimer les séquences trop longues sans séparateurs
        if len(cleaned) > 50 and ':' not in cleaned and '|' not in cleaned:
            return ''
        
        return cleaned
    
    def _is_valid_solfa_line(self, line: str) -> bool:
        """Vérifie si une ligne est une notation solfa valide"""
        if not line:
            return False
        
        # Doit contenir au moins un des caractères de note
        note_chars = set('drmfslt')
        if not any(c in line for c in note_chars):
            return False
        
        # Doit contenir des séparateurs (: ou |) OU plusieurs notes
        has_separator = ':' in line or '|' in line
        has_multiple_notes = len([c for c in line if c in note_chars]) > 1
        
        if not has_separator and not has_multiple_notes:
            return False
        
        # Ne doit pas être trop long (une ligne de notation normale)
        if len(line) > 100:
            return False
        
        return True
    
    def _normalize_solfa(self, text: str) -> str:
        """Normalise la notation solfa"""
        # Uniformiser les espaces
        text = re.sub(r'\s+', ' ', text)
        
        # Ajouter des espaces autour des séparateurs
        text = text.replace('|', ' | ')
        text = text.replace(':', ' : ')
        
        # Nettoyer les espaces multiples
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def extract_solfa_with_positions(self, image_path: str) -> Dict:
        """
        Extrait la notation solfa avec positions (pour reconstruire la structure)
        """
        img = cv2.imread(image_path)
        if img is None:
            return {"success": False, "error": "Image non trouvée"}
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Détecter les blocs de texte
        from pytesseract import Output
        
        data = pytesseract.image_to_data(binary, output_type=Output.DICT)
        
        solfa_blocks = []
        current_block = []
        current_block_num = -1
        
        for i, text in enumerate(data['text']):
            if not text.strip():
                continue
            
            cleaned = self._clean_line(text)
            if self._is_valid_solfa_line(cleaned):
                block_num = data['block_num'][i]
                
                if block_num != current_block_num:
                    if current_block:
                        solfa_blocks.append(' '.join(current_block))
                    current_block = [cleaned]
                    current_block_num = block_num
                else:
                    current_block.append(cleaned)
        
        if current_block:
            solfa_blocks.append(' '.join(current_block))
        
        return {
            "success": True,
            "solfa_lines": solfa_blocks,
            "total_lines": len(solfa_blocks)
        }


def extract_solfa_from_image(image_path: str) -> Dict:
    """Fonction principale pour l'API"""
    ocr = SolfaOCR()
    
    try:
        result = ocr.extract_solfa_with_positions(image_path)
        
        if result["success"] and result["solfa_lines"]:
            return {
                "success": True,
                "solfa_lines": result["solfa_lines"],
                "total_lines": result["total_lines"],
                "method": "enhanced_tesseract"
            }
        else:
            # Fallback: extraction simple
            simple_lines = ocr.extract_solfa_lines(image_path)
            if simple_lines:
                return {
                    "success": True,
                    "solfa_lines": simple_lines,
                    "total_lines": len(simple_lines),
                    "method": "simple_tesseract"
                }
            else:
                return {
                    "success": False,
                    "error": "Aucune notation solfa détectée",
                    "suggestion": "Vérifiez que l'image contient des caractères d r m f s l t"
                }
    
    except Exception as e:
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    print("=== Test SolfaOCR Amélioré ===\n")
    
    # Chemin du fichier
    test_image = "../Solfa.png"
    
    import os
    if os.path.exists(test_image):
        result = extract_solfa_from_image(test_image)
        
        if result["success"]:
            print(f" {result['total_lines']} ligne(s) de notation extraite(s):")
            for i, line in enumerate(result["solfa_lines"], 1):
                print(f"   {i}. {line}")
        else:
            print(f" Erreur: {result.get('error')}")
            print(f"   Suggestion: {result.get('suggestion', '')}")
    else:
        print(f" Fichier {test_image} non trouvé")
        print("Placez Solfa.png dans le dossier parent")
    
    print("\n SolfaOCR amélioré prêt !")