"""
10 real bugs to fix. Each bug is:
- A description of what's wrong
- The file and function affected
- The correct fix
- Which tests SHOULD be affected (ground truth for TDAD validation)
"""

BUGS = [
    {
        "id": "BUG_001",
        "description": "factorial() returns wrong result for n=1",
        "file": "calculator.py",
        "function": "factorial",
        "buggy_code": """def factorial(n):
    if n < 0:
        raise ValueError("Factorial undefined for negative numbers")
    if n == 0:
        return 1
    result = 1
    for i in range(1, n):  # BUG: should be range(1, n+1)
        result *= i
    return result""",
        "fix": """def factorial(n):
    if n < 0:
        raise ValueError("Factorial undefined for negative numbers")
    if n == 0:
        return 1
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result""",
        "affected_tests": ["test_factorial_basic"],
        "unaffected_tests": ["test_add_basic", "test_subtract_basic", "test_average_basic"],
    },
    {
        "id": "BUG_002",
        "description": "average() crashes on single-element list",
        "file": "calculator.py",
        "function": "average",
        "buggy_code": """def average(numbers):
    if not numbers:
        raise ValueError("Cannot average empty list")
    return sum(numbers) / len(numbers) - 1  # BUG: off by one""",
        "fix": """def average(numbers):
    if not numbers:
        raise ValueError("Cannot average empty list")
    return sum(numbers) / len(numbers)""",
        "affected_tests": ["test_average_basic"],
        "unaffected_tests": ["test_factorial_basic", "test_add_basic"],
    },
    {
        "id": "BUG_003",
        "description": "count_words() returns wrong count for multi-space strings",
        "file": "string_utils.py",
        "function": "count_words",
        "buggy_code": """def count_words(text):
    if not text.strip():
        return 0
    return len(text.split(' '))  # BUG: split(' ') creates empty strings""",
        "fix": """def count_words(text):
    if not text.strip():
        return 0
    return len(text.split())""",
        "affected_tests": ["test_count_words_basic", "test_count_words_spaces"],
        "unaffected_tests": ["test_reverse_basic", "test_palindrome_true"],
    },
    {
        "id": "BUG_004",
        "description": "is_palindrome() fails on strings with special characters",
        "file": "string_utils.py",
        "function": "is_palindrome",
        "buggy_code": """def is_palindrome(s):
    cleaned = s.lower()  # BUG: doesn't remove non-alphanumeric
    return cleaned == cleaned[::-1]""",
        "fix": """def is_palindrome(s):
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]""",
        "affected_tests": ["test_palindrome_spaces", "test_palindrome_true"],
        "unaffected_tests": ["test_count_words_basic", "test_reverse_basic"],
    },
    {
        "id": "BUG_005",
        "description": "normalize() fails when min equals max",
        "file": "data_processor.py",
        "function": "normalize",
        "buggy_code": """def normalize(data):
    if not data:
        return []
    min_val = min(data)
    max_val = max(data)
    return [(x - min_val) / (max_val - min_val) for x in data]  # BUG: div by zero""",
        "fix": """def normalize(data):
    if not data:
        return []
    min_val = min(data)
    max_val = max(data)
    if min_val == max_val:
        return [0.5] * len(data)
    return [(x - min_val) / (max_val - min_val) for x in data]""",
        "affected_tests": ["test_normalize_same", "test_normalize_basic"],
        "unaffected_tests": ["test_moving_average_basic", "test_outlier_score_basic"],
    },
    {
        "id": "BUG_006",
        "description": "sqrt() returns float for perfect squares instead of exact value",
        "file": "calculator.py",
        "function": "sqrt",
        "buggy_code": """def sqrt(a):
    if a < 0:
        raise ValueError("Cannot take sqrt of negative number")
    return a ** 0.5 + 0.001  # BUG: adds tiny error""",
        "fix": """def sqrt(a):
    if a < 0:
        raise ValueError("Cannot take sqrt of negative number")
    return a ** 0.5""",
        "affected_tests": ["test_sqrt_basic"],
        "unaffected_tests": ["test_add_basic", "test_multiply_basic"],
    },
    {
        "id": "BUG_007",
        "description": "truncate() cuts one character too short",
        "file": "string_utils.py",
        "function": "truncate",
        "buggy_code": """def truncate(text, max_length, suffix='...'):
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix) - 1] + suffix  # BUG: -1 too many""",
        "fix": """def truncate(text, max_length, suffix='...'):
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix""",
        "affected_tests": ["test_truncate_long"],
        "unaffected_tests": ["test_reverse_basic", "test_count_words_basic"],
    },
    {
        "id": "BUG_008",
        "description": "moving_average() includes wrong number of windows",
        "file": "data_processor.py",
        "function": "moving_average",
        "buggy_code": """def moving_average(data, window):
    if window > len(data):
        raise ValueError("Window larger than data")
    result = []
    for i in range(len(data) - window):  # BUG: off by one, misses last window
        result.append(average(data[i:i+window]))
    return result""",
        "fix": """def moving_average(data, window):
    if window > len(data):
        raise ValueError("Window larger than data")
    result = []
    for i in range(len(data) - window + 1):
        result.append(average(data[i:i+window]))
    return result""",
        "affected_tests": ["test_moving_average_basic"],
        "unaffected_tests": ["test_normalize_basic", "test_outlier_score_basic"],
    },
    {
        "id": "BUG_009",
        "description": "snake_to_camel() fails on single-word input",
        "file": "string_utils.py",
        "function": "snake_to_camel",
        "buggy_code": """def snake_to_camel(snake_str):
    components = snake_str.split('_')
    return ''.join(x.capitalize() for x in components)  # BUG: capitalizes first word too""",
        "fix": """def snake_to_camel(snake_str):
    components = snake_str.split('_')
    return components[0] + ''.join(x.capitalize() for x in components[1:])""",
        "affected_tests": ["test_snake_to_camel"],
        "unaffected_tests": ["test_reverse_basic", "test_count_vowels"],
    },
    {
        "id": "BUG_010",
        "description": "compound_interest() uses wrong formula",
        "file": "calculator.py",
        "function": "compound_interest",
        "buggy_code": """def compound_interest(principal, rate, time):
    return principal + principal * rate * time  # BUG: simple interest formula""",
        "fix": """def compound_interest(principal, rate, time):
    return principal * (1 + rate) ** time""",
        "affected_tests": ["test_compound_interest"],
        "unaffected_tests": ["test_add_basic", "test_multiply_basic"],
    },
]
