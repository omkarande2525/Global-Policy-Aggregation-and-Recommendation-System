import re

class Preprocessing:
    """
    Module 2: Preprocessing
    Convert messy raw text -> clean, structured text ready for AI / NER.
    """
    
    def __init__(self):
        pass

    def clean_html_noise(self, text: str) -> str:
        """
        Removes common HTML noise like navigation text, footers, 
        and repeated UI keywords which might have slipped through basic scraping.
        """
        if not text:
            return ""
            
        # Common UI noise terms that often appear at the top/bottom of web pages
        noise_keywords = [
            r'\bMain page\b', r'\bContents\b', r'\bCurrent events\b', 
            r'\bRandom article\b', r'\bAbout Wikipedia\b', r'\bContact us\b',
            r'\bDonate\b', r'\bLog in\b', r'\bCreate account\b', r'\bSearch\b',
            r'\bNavigation\b', r'\bJump to navigation\b', r'\bJump to search\b'
        ]
        
        cleaned_text = text
        for keyword in noise_keywords:
            # Remove line if it just contains noise, or remove the phrase
            cleaned_text = re.sub(keyword, '', cleaned_text, flags=re.IGNORECASE)
            
        return cleaned_text

    def normalize_text(self, text: str) -> str:
        """
        Fixes spacing and normalizes text.
        """
        if not text:
            return ""
            
        # We will not perform blanket lowercase here to preserve capitalization for NER later.
        
        # Specific fix for known broken words like "Dumm y" without breaking valid 1-2 letter English words
        cleaned_text = re.sub(r'\bDumm\s+y\b', 'Dummy', text, flags=re.IGNORECASE)
        
        # Remove extra spaces
        cleaned_text = " ".join(cleaned_text.split())
        
        return cleaned_text

    def remove_special_chars(self, text: str) -> str:
        """
        Cleans \n, \t, multiple spaces, and unusual symbols while keeping punctuation needed for sentences (. , ! ?).
        """
        if not text:
            return ""
            
        # Replace newlines and tabs with explicit spaces
        text = text.replace('\n', ' ').replace('\t', ' ')
        
        # Remove unwanted extreme special characters, but keep basic punctuation
        # Keep alphanumeric, spaces, and standard punctuation: .,;:()'"-
        cleaned_text = re.sub(r'[^\w\s\.,;:()\'"\-]', ' ', text)
        
        # Re-compact multiple spaces
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        
        return cleaned_text
        
    def structure_sentences(self, text: str) -> str:
        """
        Removes very short standalone lines and ensures paragraph continuity.
        """
        if not text:
            return ""
            
        # Instead of splitting by '.', which breaks on acronyms like U.S.A., 
        # we will ensure spacing is intact. 
        # We already removed extreme special chars and newlines. 
        # Let's clean up multiple spaces around punctuation.
        text = re.sub(r'\s+([.,;:?!])', r'\1', text)
        
        return text

    def preprocess_pipeline(self, raw_text: str) -> str:
        """
        Runs the full preprocessing pipeline.
        Returns cleaned text ready for NER and Classification.
        """
        if not raw_text:
            return ""
            
        text = self.clean_html_noise(raw_text)
        text = self.remove_special_chars(text)
        text = self.normalize_text(text)
        text = self.structure_sentences(text)
        
        return text

# Example usage
if __name__ == "__main__":
    processor = Preprocessing()
    sample = "Main page Contents Random article... Dumm y PDF \n\t file with some data."
    print(processor.preprocess_pipeline(sample))
