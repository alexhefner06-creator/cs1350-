
def total_by_category(purchases):
    totals = {}

    for category, amount in purchases:
        totals[category] = totals.get(category, 0) + amount

    return totals

purchases = [
    ("food", 12.5),
    ("books", 30.0),
    ("food", 7.5),
    ("games", 20.0),
    ("books", 15.0),
]

print(total_by_category(purchases))

# Problem 2

def compare_rosters(cs, math):
    cs_set = set(cs)
    math_set = set(math)

    return {
        "both": sorted(cs_set & math_set),
        "either": sorted(cs_set | math_set),
        "exactly_one": sorted(cs_set ^ math_set)
    }

cs = ["alice", "bob", "carol", "dave"]
math = ["carol", "eve", "alice", "frank"]

print(compare_rosters(cs, math))


# Problem 3

import re

def find_dates(text):
    pattern = r"\d{4}-\d{2}-\d{2}"
    return re.findall(pattern, text)

text = """
Project due 2026-12-10. Exam on 2026-12-15,
grades posted by 2026-12-20. Meet in room 2026-A at 12-30.
"""

print(find_dates(text))

# Problem 4

class Rectangle:
    def __init__(self, width, height):
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be greater than 0")

        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)

    def __eq__(self, other):
        return self.width == other.width and self.height == other.height

    def __repr__(self):
        return f"Rectangle({self.width}, {self.height})"

r = Rectangle(3, 4)

print(r.area())             # 12
print(r.perimeter())        # 14
print(r)                    # Rectangle(3, 4)
print(r == Rectangle(3, 4)) # True
print(r == Rectangle(4, 3)) # False

Rectangle(0, 5)             # raises ValueError
Rectangle(2, -1)            # raises ValueError

# Problem 5

def is_palindrome(s):
    if len(s) <= 1:
        return True
    if s[0] != s[-1]:
        return False
    return is_palindrome(s[1:-1])

print(is_palindrome("racecar"))  # True
print(is_palindrome("abba"))     # True
print(is_palindrome("hello"))    # False
print(is_palindrome("abca"))     # False
print(is_palindrome("a"))        # True
print(is_palindrome(""))         # True