import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from calculator import (
    add, subtract, multiply, divide, power,
    sqrt, average, percentage, compound_interest, factorial
)

def test_add_basic(): assert add(2, 3) == 5
def test_add_negative(): assert add(-1, 1) == 0
def test_add_floats(): assert abs(add(0.1, 0.2) - 0.3) < 1e-10

def test_subtract_basic(): assert subtract(5, 3) == 2
def test_subtract_negative(): assert subtract(3, 5) == -2

def test_multiply_basic(): assert multiply(3, 4) == 12
def test_multiply_zero(): assert multiply(5, 0) == 0

def test_divide_basic(): assert divide(10, 2) == 5.0
def test_divide_by_zero():
    with pytest.raises(ValueError): divide(1, 0)

def test_power_basic(): assert power(2, 3) == 8
def test_power_zero(): assert power(5, 0) == 1

def test_sqrt_basic(): assert abs(sqrt(9) - 3.0) < 1e-10
def test_sqrt_negative():
    with pytest.raises(ValueError): sqrt(-1)

def test_average_basic(): assert average([1, 2, 3]) == 2.0
def test_average_empty():
    with pytest.raises(ValueError): average([])

def test_percentage_basic(): assert percentage(25, 100) == 25.0
def test_percentage_zero_total():
    with pytest.raises(ValueError): percentage(1, 0)

def test_compound_interest():
    result = compound_interest(1000, 0.05, 1)
    assert abs(result - 1050.0) < 0.01

def test_factorial_basic(): assert factorial(5) == 120
def test_factorial_zero(): assert factorial(0) == 1
def test_factorial_negative():
    with pytest.raises(ValueError): factorial(-1)
