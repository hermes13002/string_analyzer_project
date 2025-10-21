import hashlib
import collections
import re

def analyze_string(value: str) -> dict:
    
    # SHA-256 Hash
    sha256_hash = hashlib.sha256(value.encode('utf-8')).hexdigest()
    
    # length
    length = len(value)
    
    # check if it is Palindrome (case-insensitive)
    normalized_str = re.sub(r'[^a-z0-9]', '', value.lower())
    is_palindrome = normalized_str == normalized_str[::-1]
    
    # number of unique Characters
    unique_characters = len(set(value))
    
    # word Count
    word_count = len(value.split())
    
    # character frequency mapping
    # using collections.Counter for a efficient way to count
    character_frequency_map = dict(collections.Counter(value))
    
    # return a dictionary containing all computed properties
    return {
        "length": length,
        "is_palindrome": is_palindrome,
        "unique_characters": unique_characters,
        "word_count": word_count,
        "sha256_hash": sha256_hash,
        "character_frequency_map": character_frequency_map
    }