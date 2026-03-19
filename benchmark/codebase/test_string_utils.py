import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from string_utils import (
    reverse_string, count_words, capitalize_words,
    remove_duplicates, is_palindrome, truncate,
    count_vowels, snake_to_camel
)

def test_reverse_basic(): assert reverse_string("hello") == "olleh"
def test_reverse_empty(): assert reverse_string("") == ""

def test_count_words_basic(): assert count_words("hello world") == 2
def test_count_words_empty(): assert count_words("") == 0
def test_count_words_spaces(): assert count_words("  ") == 0

def test_capitalize_basic():
    assert capitalize_words("hello world") == "Hello World"

def test_remove_duplicates_basic():
    result = remove_duplicates("the cat sat on the mat")
    assert "the" in result
    words = result.split()
    assert len(words) == len(set(w.lower() for w in words))

def test_palindrome_true(): assert is_palindrome("racecar") == True
def test_palindrome_false(): assert is_palindrome("hello") == False
def test_palindrome_spaces(): assert is_palindrome("A man a plan a canal Panama") == True

def test_truncate_short(): assert truncate("hi", 10) == "hi"
def test_truncate_long(): assert truncate("hello world", 8) == "hello..."

def test_count_vowels(): assert count_vowels("hello") == 2
def test_count_vowels_upper(): assert count_vowels("HELLO") == 2

def test_snake_to_camel():
    assert snake_to_camel("hello_world") == "helloWorld"
