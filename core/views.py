import hashlib
from django.http import JsonResponse
from rest_framework.decorators import api_view
from datetime import datetime, timezone
import re

def isPalindrome(s):
    """
    check if a number is palindrome and return True otherwise false
    """
    new_s = [c for c in s if c.isalpha()]
    n = len(new_s)
    left, right = 0, n - 1

    while left < right:
        if not new_s[left] == new_s[right]:
            return False
        left += 1
        right -= 1
    return True

def unique_characters(s):
    """
    counts unique characters in the string s
    """
    s_map = {} # to store the unique xter as key and count as valuee
    for c in s:
        if " " == c:
            continue
        s_map[c] = 1 + s_map.get(c, 0)
    return len(s_map)

def word_count(s):
    """
    count number of words in string s sepated by space xter
    """
    list_s = s.split()
    return len(list_s)

def sha256_hash(s):
    """hash the string s using sha256"""
    m = hashlib.sha256(s.encode())
    return m.hexdigest()

def character_freq(s):
    """
    return a dict of xters mapped to their count in string s
    """
    count_map = {}
    for c in s:
        if " " == c:
            continue
        count_map[c] = 1 + count_map.get(c, 0)
    return count_map

#endpoints
strings = []
time = datetime.now(timezone.utc).isoformat()
if time.endswith('+00:00'):
    time = time[:-6] + 'Z'

def parse_natural_query(query: str) -> dict:
    """
    Parse natural language query into filters dict.
    Raises ValueError if unable to parse meaningfully.
    """
    query_lower = query.lower().strip()
    if not query_lower:
        raise ValueError("Empty query")

    filters = {}

    # Detect palindrome
    if 'palindrom' in query_lower:
        filters['is_palindrome'] = True

    # Detect word count (single word)
    if any(phrase in query_lower for phrase in ['single word', 'one word']):
        filters['word_count'] = 1

    # Detect length constraints
    length_match = re.search(r'longer than (\d+)', query_lower)
    if length_match:
        try:
            filters['min_length'] = int(length_match.group(1)) + 1
        except ValueError:
            raise ValueError("Invalid number in length constraint")

    # Detect contains character
    if any(word in query_lower for word in ['contain', 'containing']):
        # For specific letter
        letter_match = re.search(r'letter (\w)', query_lower)
        if letter_match:
            filters['contains_character'] = letter_match.group(1)
        # For first vowel heuristic
        elif 'first vowel' in query_lower:
            filters['contains_character'] = 'a'  # 'a' as the first vowel

    # If no filters were parsed, raise error
    if not filters:
        raise ValueError("Unable to parse meaningful filters from query")

    return filters

def has_conflicting_filters(filters: dict) -> bool:
    """
    Check for conflicting filters, e.g., min_length > max_length.
    Extend as needed for more conflicts.
    """
    if 'min_length' in filters and 'max_length' in filters:
        if filters['min_length'] > filters['max_length']:
            return True
    # Add more conflict checks here if needed (e.g., word_count=0)
    return False

def apply_filters(items: list, filters: dict):
    """
    Apply filters to the list of items
    Returns filtered list.
    """
    response = []
    for item in items:
        prop = item.get("properties", {})
        val = item.get("value", "")
        matches_all = True
        for k, v in filters.items():
            if k == 'min_length':
                if not (prop.get("length", 0) >= v):
                    matches_all = False
                    break
            elif k == 'max_length':
                if not (prop.get("length", 0) <= v):
                    matches_all = False
                    break
            elif k == 'contains_character':
                if v not in val:
                    matches_all = False
                    break
            else:
                if prop.get(k, None) != v:
                    matches_all = False
                    break
        if matches_all:
            response.append(item)
    return response

@api_view(["POST", "GET"])
def analyze_string(request):
    """returns an analyzed string as result"""
    if request.method == "POST":
       data = request.data.get("value")
       # check if the key "value" is not provided
       if not data:
           return JsonResponse({"message": 'Invalid request body or missing "value" field'}, status=400)
       
       #check if the value from the posted data is of type string
       if not isinstance(data, str):
           return JsonResponse({"message": 'Invalid data type for "value" (must be string)'}, status=422)
       
       #check if the data is already stored
       if any(item.get("value") == data for item in strings):
           return JsonResponse({"message": 'String already exists in the system'}, status=409)
       
       response = {
           "id": sha256_hash(data),
           "value": data,
           "properties": {
               "length": len(data),
                "is_palindrome": isPalindrome(data),
                "unique_characters": unique_characters(data),
                "word_count": word_count(data),
                "sha256_hash": sha256_hash(data),
                "character_frequency_map": character_freq(data),
                "created_at": time
           }
       }
       strings.append(response)
       print(strings)
       return JsonResponse(response, status=201)
    
    else:
        data = request.query_params
        is_palindrome = data.get("is_palindrome")
        min_length = data.get("min_length")
        max_length = data.get("max_length")
        wordcount = data.get("word_count")
        contains_character = data.get("contains_character")

        filters = {}
        if is_palindrome:
            filters['is_palindrome'] = is_palindrome.lower() == 'true'

        if min_length is not None:
            try:
                filters['min_length'] = int(min_length)
            except ValueError:
                return JsonResponse({"message": 'Invalid query parameter values or types'}, status=400)
        if max_length is not None:
            try:
                filters['max_length'] = int(max_length)
            except ValueError:
                return JsonResponse({"message": 'Invalid query parameter values or types'}, status=400)
        if wordcount is not None:
            try:
                filters['word_count'] = int(wordcount)
            except ValueError:
                return JsonResponse({"message": 'Invalid query parameter values or types'}, status=400)
        if contains_character is not None:
            if not isinstance(contains_character, str) or len(contains_character) == 0:
                return JsonResponse({"message": 'Invalid query parameter values or types'}, status=400)
            filters['contains_character'] = contains_character

        if not filters:
            return JsonResponse({"data": strings}, status=200)


        response = apply_filters(strings, filters)

        return JsonResponse({
            "data": response,
            "count": len(response),
            "filters_applied": {
                "is_palindrome": is_palindrome,
                "min_length": min_length,
                "max_length": max_length,
                "word_count": wordcount,
                "contains_character": contains_character
            }}, status=200)

@api_view(["GET", "DELETE"])
def get_analyzed_string(request, string_value):
    """
    return the analyzed string of the value passed in nthe params
    if it exists in our storage
    """
    if request.method == "GET":
        found_item = None
        for i in range(len(strings)):
            if strings[i].get("value") == string_value:
                found_item = strings[i]
                break

        if found_item:
            response = {
                "id": sha256_hash(string_value),
                "value": string_value,
                "properties": {
                    "length": len(string_value),
                        "is_palindrome": isPalindrome(string_value),
                        "unique_characters": unique_characters(string_value),
                        "word_count": word_count(string_value),
                        "sha256_hash": sha256_hash(string_value),
                        "character_frequency_map": character_freq(string_value),
                        "created_at": time
                }
            }
            return JsonResponse(response, status=200)
        else:
            return JsonResponse({"message": "String does not exist in the system"}, status=404)
    else:
        found_index = -1
        for i, item in enumerate(strings):
            if item.get("value") == string_value:
                found_index = i
                break

        if found_index == -1:
            return JsonResponse({"message": "String does not exist in the system"}, status=404)

        del strings[found_index]
        return JsonResponse({}, status=204)
    
@api_view(["GET"])
def filter_by_natural_language(request):
    """
    Filters strings based on natural language query.
    """
    query = request.query_params.get("query")
    if not query:
        return JsonResponse({"message": "Missing 'query' parameter"}, status=400)

    try:
        parsed_filters = parse_natural_query(query)
    except ValueError as e:
        return JsonResponse({"message": f"Unable to parse natural language query: {str(e)}"}, status=400)

    if has_conflicting_filters(parsed_filters):
        return JsonResponse({"message": "Query parsed but resulted in conflicting filters"}, status=422)

    # Apply filters
    filtered_data = apply_filters(strings, parsed_filters)

    return JsonResponse({
        "data": filtered_data,
        "count": len(filtered_data),
        "interpreted_query": {
            "original": query,
            "parsed_filters": parsed_filters
        }
    }, status=200)
    