"""
A realistic calculator module with interdependent functions.
Has real bugs we will ask agents to fix.
"""

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

def power(a, b):
    return a ** b

def sqrt(a):
    if a < 0:
        raise ValueError("Cannot take sqrt of negative number")
    return a ** 0.5

def average(numbers):
    if not numbers:
        raise ValueError("Cannot average empty list")
    return sum(numbers) / len(numbers)

def percentage(value, total):
    if total == 0:
        raise ValueError("Total cannot be zero")
    return (value / total) * 100

def compound_interest(principal, rate, time):
    return principal * (1 + rate) ** time

def factorial(n):
    if n < 0:
        raise ValueError("Factorial undefined for negative numbers")
    if n == 0:
        return 1
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result
