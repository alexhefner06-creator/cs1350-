class Library:
    def __init__(self):
        self.books = {}

    def add_book(self, isbn, title, author, copies):
        """Add a book; if the ISBN already exists, add to its copy count."""
        if isbn in self.books:
            self.books[isbn]["copies"] += copies
        else:
            self.books[isbn] = {"title": title, "author": author, "copies": copies}

    def checkout(self, isbn):
        """Decrease copies by 1 and return True; False if unknown or none left."""
        book = self.books.get(isbn)
        if book is None or book["copies"] <= 0:
            return False
        book["copies"] -= 1
        return True

    def by_author(self, author):
        """Return a sorted list of titles by the author (case-insensitive)."""
        target = author.strip().lower()
        return sorted(
            book["title"]
            for book in self.books.values()
            if book["author"].strip().lower() == target
        )

    def inventory_value(self, prices):
        """Total value (copies * price) of all books whose ISBN is in prices."""
        return sum(
            book["copies"] * prices[isbn]
            for isbn, book in self.books.items()
            if isbn in prices
        )

    def low_stock(self, threshold):
        """Return {isbn: copies} for books with fewer than threshold copies."""
        return {
            isbn: book["copies"]
            for isbn, book in self.books.items()
            if book["copies"] < threshold
        }


if __name__ == "__main__":
    lib = Library()
    lib.add_book("111", "Python Basics", "Frank Herbert", 3)
    lib.add_book("222", "Data Science", "Jane Austen", 1)
    lib.add_book("333", "Advanced Python", "Jane Austen", 2)
    lib.add_book("111", "Python Basics", "Frank Herbert", 2)

    print(lib.checkout("222"))
    print(lib.checkout("222"))
    print(lib.checkout("999"))
    print(lib.by_author("Jane Austen"))
    print(lib.inventory_value({"111": 20.0, "333": 30.0, "999": 5.0}))
    print (lib.low_stock(3))


#Problem 2

class Session:
    def __init__(self, title):
        self.title = title
        self.attendees = set()

    def register(self, name):
        self.attendees.add(name)

    def unregister(self, name):
        self.attendees.discard(name) 

    def attendee_count(self):
        return len(self.attendees)


def attended_all(sessions):
    if not sessions:
        return set()
    result = set(sessions[0].attendees)
    for s in sessions[1:]:
        result = result & s.attendees 
    return result


def attended_exactly_one(sessions):
    counts = {}
    for s in sessions:
        for name in s.attendees:
            counts[name] = counts.get(name, 0) + 1
    return {name for name, c in counts.items() if c == 1}


def no_shows(registered, sessions):
    attended = set()
    for s in sessions:
        attended = attended | s.attendees
    return registered - attended  


def summary(sessions):
    everyone = set()
    for s in sessions:
        print(f"{s.title}: {s.attendee_count()} attendees")
        everyone = everyone | s.attendees
    print(f"Distinct attendees: {len(everyone)}")

keynote = Session("Keynote")
for p in ["Ana", "Ben", "Cruz", "Dee"]:
    keynote.register(p)

workshop = Session("Workshop")
for p in ["Ana", "Cruz", "Eli"]:
    workshop.register(p)

panel = Session("Panel")
for p in ["Ana", "Dee", "Eli", "Fay"]:
    panel.register(p)

workshop.unregister("Eli")
workshop.unregister("Zed")                      
print(workshop.attendee_count())                

sessions = [keynote, workshop, panel]
print(attended_all(sessions))                   
print(attended_exactly_one(sessions))           
print(no_shows({"Ana", "Ben", "Fay", "Gus"}, sessions))  

summary(sessions)

#Problem 4

from abc import ABC, abstractmethod


class Room(ABC):
    def __init__(self, number, nights):
        Room.validate_nights(nights)
        self.number = number
        self.nights = nights

    @abstractmethod
    def cost(self):
        pass

    def receipt(self):
        return f"Room {self.number} ({self.nights} nights): ${self.cost():.2f}"

    @staticmethod
    def validate_nights(nights):
        if nights <= 0:
            raise ValueError("Nights must be positive")


class StandardRoom(Room):
    def __init__(self, number, nights, rate=100.00):
        super().__init__(number, nights)
        self.rate = rate

    def cost(self):
        return self.nights * self.rate


class DeluxeRoom(StandardRoom):
    def __init__(self, number, nights, rate=100.00, breakfast=15.00):
        super().__init__(number, nights, rate)
        self.breakfast = breakfast

    def cost(self):
        return super().cost() + self.nights * self.breakfast


class Suite(Room):
    def __init__(self, number, nights, rate=250.00, discount_pct=0.10):
        super().__init__(number, nights)
        self.rate = rate
        self.discount_pct = discount_pct

    def cost(self):
        total = self.nights * self.rate
        if self.nights >= 3:
            total *= (1 - self.discount_pct)
        return total


def invoice(rooms):
    total = 0
    for room in rooms:
        print(room.receipt())
        total += room.cost()
    print(f"Total: ${total:.2f}")
    return total


rooms = [
    StandardRoom(101, 2),
    DeluxeRoom(205, 2, rate=120.00),
    Suite(901, 3),
]

total = invoice(rooms)

try:
    Room.validate_nights(0)
except ValueError as e:
    print("Caught:", e)


#Problem 5

class Duration:
    def __init__(self, hours=0, minutes=0, seconds=0):
        self.total_seconds = hours * 3600 + minutes * 60 + seconds

    def _normalize(self):
        h, rem = divmod(self.total_seconds, 3600)
        m, s = divmod(rem, 60)
        return h, m, s

    def __str__(self):
        h, m, s = self._normalize()
        return f"{h}:{m:02d}:{s:02d}"

    def __repr__(self):
        h, m, s = self._normalize()
        return f"Duration({h}, {m}, {s})"

    def __len__(self):
        return self.total_seconds

    def __getitem__(self, unit):
        h, m, s = self._normalize()
        if unit == "hours":
            return h
        if unit == "minutes":
            return m
        if unit == "seconds":
            return s
        raise KeyError(unit)

    def __bool__(self):
        return self.total_seconds > 0

    def __add__(self, other):
        return Duration(seconds=self.total_seconds + other.total_seconds)

    def __sub__(self, other):
        result = self.total_seconds - other.total_seconds
        if result < 0:
            raise ValueError("Negative duration")
        return Duration(seconds=result)

    def __mul__(self, n):
        return Duration(seconds=self.total_seconds * n)

    def __eq__(self, other):
        if not isinstance(other, Duration):
            return NotImplemented
        return self.total_seconds == other.total_seconds

    def __lt__(self, other):
        if not isinstance(other, Duration):
            return NotImplemented
        return self.total_seconds < other.total_seconds


a = Duration(1, 5, 9)
b = Duration(0, 59, 51)

print(a)                        
print(b)                        
print(repr(a))                 

print(len(a))                   
print(a["minutes"])             
print(bool(Duration()))         

c = a + b
print(c)                        
print(a - b)                    
print(b * 2)                    

print(a == Duration(0, 65, 9))  
print(b < a)                    

try:
    print(b - a)
except ValueError as e:
    print("Caught:", e)

try:
    print(a["days"])
except KeyError:
    print("Caught: bad unit")