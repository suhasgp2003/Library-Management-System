from django.core.exceptions import ValidationError

def _isbn13_check_digit(first_twelve):
    total = sum(int(char) * (1 if index % 2 == 0 else 3) for index, char in enumerate(first_twelve))
    return str(-total % 10)

def _is_isbn10(isbn):
    # isascii() matters: isdigit() alone accepts characters such as '²' that int() rejects.
    if len(isbn) != 10 or not isbn.isascii() or not isbn[:9].isdigit() or not (isbn[-1].isdigit() or isbn[-1] == 'X'):
        return False
    return sum((10 - index) * (10 if char == 'X' else int(char)) for index, char in enumerate(isbn)) % 11 == 0

def normalise_isbn(value):
    """Strip separators and turn a valid ISBN-10 into ISBN-13, so each book has one form."""
    isbn = value.replace('-', '').replace(' ', '').upper()
    if _is_isbn10(isbn):
        isbn = '978' + isbn[:9]
        isbn += _isbn13_check_digit(isbn)
    return isbn

def validate_isbn(value):
    isbn = normalise_isbn(value)
    if len(isbn) != 13 or not isbn.isascii() or not isbn.isdigit() or isbn[-1] != _isbn13_check_digit(isbn[:12]):
        raise ValidationError('Enter a valid ISBN-10 or ISBN-13, including its check digit.')
