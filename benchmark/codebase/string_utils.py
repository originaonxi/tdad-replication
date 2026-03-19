def reverse_string(s):
    return s[::-1]

def count_words(text):
    if not text.strip():
        return 0
    return len(text.split())

def capitalize_words(text):
    return ' '.join(word.capitalize() for word in text.split())

def remove_duplicates(text):
    words = text.split()
    seen = set()
    result = []
    for word in words:
        if word.lower() not in seen:
            seen.add(word.lower())
            result.append(word)
    return ' '.join(result)

def is_palindrome(s):
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]

def truncate(text, max_length, suffix='...'):
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def count_vowels(text):
    return sum(1 for c in text.lower() if c in 'aeiou')

def snake_to_camel(snake_str):
    components = snake_str.split('_')
    return components[0] + ''.join(x.capitalize() for x in components[1:])
