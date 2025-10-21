import re

# define custom exceptions to send specific error codes
class ParseError(Exception):
    # Raised when the query cannot be understood.
    pass

class ConflictError(Exception):
    # Raised when the query parses but has conflicting rules
    pass

def parse_natural_language_query(query: str) -> dict:
    # Parses a simple natural language query into a filter dictionary.
    
    # Raises:
    #     ParseError: If the query is empty or no known filters are found.
    #     ConflictError: If the query results in impossible filters.
    query = query.lower().strip()
    if not query:
        raise ParseError("Query cannot be empty")

    filters = {}

    # check for 'palindrome'
    if "palindrome" in query or "palindromic" in query:
        filters['is_palindrome'] = True

    # check for 'word_count'
    if "single word" in query or "one word" in query:
        filters['word_count'] = 1
    
    # look for "X words"
    word_match = re.search(r"(\d+) words?", query)
    if word_match:
        filters['word_count'] = int(word_match.group(1))

    # check for 'length' (min/max)
    # "longer than 10" -> min_length = 11
    longer_match = re.search(r"(longer|more) than (\d+)", query)
    if longer_match:
        num = int(longer_match.group(2))
        filters['min_length'] = num + 1

    # "shorter than 10" -> max_length = 9
    shorter_match = re.search(r"(shorter|less) than (\d+)", query)
    if shorter_match:
        num = int(shorter_match.group(2))
        filters['max_length'] = num - 1

    # check for 'contains_character'
    if "first vowel" in query:
        filters['contains_character'] = 'a'

    # "containing the letter z"
    letter_match = re.search(r"contain.* (letter|character) '?([a-z])'?", query)
    if letter_match:
        filters['contains_character'] = letter_match.group(2)

    # Error Handling 
    # 400 Bad Request: If we couldn't find *any* rules
    if not filters:
        raise ParseError("Unable to parse natural language query")

    # 422 Unprocessable Entity: If rules conflict
    if 'min_length' in filters and 'max_length' in filters and filters['min_length'] > filters['max_length']:
        raise ConflictError(
            f"Query parsed but resulted in conflicting filters: "
            f"min_length ({filters['min_length']}) cannot be greater than max_length ({filters['max_length']})"
        )
            
    return filters