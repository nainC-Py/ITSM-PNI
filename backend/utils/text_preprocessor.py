import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Download required NLTK data
# Use a more robust download approach
def download_nltk_resources():
    resources = [
        'punkt',
        'stopwords',
        'wordnet',
        'omw-1.4'
    ]
    nltk.download('punkt_tab')
    for resource in resources:
        try:
            nltk.data.find(f'tokenizers/{resource}' if resource == 'punkt' else f'corpora/{resource}')
            print(f"Resource {resource} already downloaded")
        except LookupError:
            print(f"Downloading {resource}...")
            nltk.download(resource, quiet=True)
            print(f"Downloaded {resource}")

# Run the download function
download_nltk_resources()

class TextPreprocessor:
    def __init__(self, remove_stopwords=True, lemmatize=True):
        self.remove_stopwords = remove_stopwords
        self.lemmatize = lemmatize
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        
        # Add IT-specific stopwords (customize as needed)
        self.it_stop_words = {'please', 'thanks', 'thank', 'you', 'hello', 'hi', 'hey', 'dear'}
        self.stop_words.update(self.it_stop_words)
        
        # Technical terms to preserve (customize based on your domain)
        self.preserve_terms = {'api', 'vpn', 'sql', 'http', 'https', 'url', 'pdf', 'csv', 'excel', 
                              'login', 'password', 'username', 'admin', 'server', 'database'}

    def preprocess(self, text):
        """Preprocess text for embedding."""
        if not text or not isinstance(text, str):
            return ""
            
        # Lowercase text
        text = text.lower()
        
        # Preserve special patterns before removing punctuation
        # Fractions, dates, versions (e.g., 26/27, 04/15/2023, 10.2.1)
        special_patterns = re.findall(r'\b\d+[/.-]\d+(?:[/.-]\d+)*\b', text)
        
        # Preserve numbers and error codes (patterns like 2627, ABC123, ID-123)
        error_codes = re.findall(r'[a-z]+-\d+|\b[a-z]+\d+\b', text, re.IGNORECASE)
        standalone_numbers = re.findall(r'\b\d+\b', text)
        
        # Remove punctuation except hyphens in error codes
        text = ''.join([c for c in text if c not in string.punctuation or c == '-'])
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords but keep technical terms and numbers
        if self.remove_stopwords:
            tokens = [token for token in tokens if token not in self.stop_words or 
                    token in self.preserve_terms or 
                    token.isdigit()]  # Preserve numeric tokens
        
        # Lemmatize (only non-numeric tokens)
        if self.lemmatize:
            tokens = [self.lemmatizer.lemmatize(token) if not token.isdigit() else token 
                    for token in tokens]
        
        # Replace special patterns that contain punctuation (they were lost during punctuation removal)
        for pattern in special_patterns:
            # Check if components of the pattern were preserved separately
            pattern_parts = re.split(r'[/.-]', pattern)
            for part in pattern_parts:
                if part in tokens:
                    tokens.remove(part)  # Remove the individual parts
            tokens.append(pattern)  # Add back the complete pattern
        
        # Add back other preserved patterns
        tokens.extend([code for code in error_codes if code not in tokens])
        tokens.extend([num for num in standalone_numbers if num not in tokens])
        
        # Join tokens back to string
        preprocessed_text = ' '.join(tokens)
        
        # Remove extra whitespace
        preprocessed_text = re.sub(r'\s+', ' ', preprocessed_text).strip()
        
        return preprocessed_text