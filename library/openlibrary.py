"""Look up book details by ISBN from Open Library (no API key required)."""
from datetime import datetime
import requests
from django.core.cache import cache

API_URL = 'https://openlibrary.org/api/books'
COVER_PREFIX = 'https://covers.openlibrary.org/'
FOUND_SECONDS = 24 * 60 * 60
MISSING_SECONDS = 60 * 60
DATE_FORMATS = ['%Y-%m-%d', '%B %d, %Y', '%b %d, %Y', '%d %B %Y', '%d %b %Y']

class LookupUnavailable(Exception):
    """Open Library could not be reached or sent an unusable response."""

def full_date(text):
    """ISO date, or '' when the source gives only a year or month."""
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), date_format).date().isoformat()
        except ValueError:
            continue
    return ''

def parse_book(record):
    published = str(record.get('publish_date') or '')
    cover = str((record.get('cover') or {}).get('medium') or '')
    return {
        'title': str(record.get('title') or '')[:100],
        'author': ', '.join(item['name'] for item in record.get('authors') or [])[:100],
        'publisher': str((record.get('publishers') or [{'name': ''}])[0]['name'])[:100],
        'published_date': full_date(published),
        'published_text': published,
        'cover': cover if cover.startswith(COVER_PREFIX) else '',
    }

def lookup(isbn):
    """Return form-ready details for a normalised, validated ISBN, or None if unknown."""
    key = f'openlibrary:{isbn}'
    cached = cache.get(key)
    if cached is not None:
        return cached or None
    bibkey = f'ISBN:{isbn}'
    try:
        response = requests.get(API_URL, params={'bibkeys': bibkey, 'format': 'json', 'jscmd': 'data'}, headers={'User-Agent': 'ReadingRoomLibrary/1.0'}, timeout=(3, 8))
        response.raise_for_status()
        record = response.json().get(bibkey)
        book = parse_book(record) if record else {}
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError) as error:
        raise LookupUnavailable from error
    cache.set(key, book, FOUND_SECONDS if book else MISSING_SECONDS)
    return book or None
