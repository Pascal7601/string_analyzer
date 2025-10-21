import hashlib
from django.http import JsonResponse
from rest_framework.decorators import api_view
from datetime import datetime, timezone

print(datetime.utcnow())
print(datetime.now(timezone.utc).isoformat())
print(datetime.utcnow().isoformat())


def is_palindrome(s):
    """
    check if a number is palindrome and return True otherwise false
    """
    new_s = [c for c in s if c.isalpha()]
    n = len(new_s)
    left, right = 0, n - 1
    print(new_s)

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
@api_view(["POST"])
def analyze_string(request):
    """returns an analyzed string as result"""
    time = datetime.now(timezone.utc).isoformat()
    if time.endswith('+00:00'):
        time = time[:-6] + 'Z'

    if request.method == "POST":
       data = request.POST.get("value")
       # check if the key "value" is not provided
       if not data:
           return JsonResponse({"message": 'Invalid request body or missing "value" field'}, status=400)
       
       #check if the value from the posted data is of type string
       if not isinstance(data, str):
           return JsonResponse({"message": 'Invalid request body or missing "value" field'}, status=400)
       
       #check if the data is already stored
       if data in strings:
           return JsonResponse({"message": 'Invalid data type for "value" (must be string)'}, status=422)
       strings.append(data)
       response = {
           "id": sha256_hash(data),
           "value": data,
           "properties": {
               "length": len(data),
                "is_palindrome": is_palindrome(data),
                "unique_characters": unique_characters(data),
                "word_count": word_count(data),
                "sha256_hash": sha256_hash(data),
                "character_frequency_map": character_freq(data),
                "created_at": time
           }
       }
    return JsonResponse(response, status=201)