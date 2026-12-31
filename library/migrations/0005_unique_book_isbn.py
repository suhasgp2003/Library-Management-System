"""Store every ISBN in one form, then let the database reject duplicates."""
from django.db import migrations, models
import library.validators

def normalise_isbns(apps, schema_editor):
    alias = schema_editor.connection.alias
    Book = apps.get_model('library', 'Book')
    owners = {}
    for pk, isbn in Book.objects.using(alias).order_by('pk').values_list('pk', 'isbn_number'):
        owners.setdefault(library.validators.normalise_isbn(isbn), []).append(pk)
    duplicates = {isbn: pks for isbn, pks in owners.items() if len(pks) > 1}
    if duplicates:
        details = '; '.join(f'{isbn}: book ids {pks}' for isbn, pks in duplicates.items())
        raise RuntimeError(f'Several books share an ISBN. Nothing was changed. Correct these records before migrating: {details}')
    for isbn, (pk,) in owners.items():
        Book.objects.using(alias).filter(pk=pk).exclude(isbn_number=isbn).update(isbn_number=isbn)

class Migration(migrations.Migration):
    dependencies = [('library', '0004_reminderlog_reservation_alter_book_options_and_more')]
    operations = [
        migrations.RunPython(normalise_isbns, migrations.RunPython.noop),
        migrations.AlterField(model_name='book', name='isbn_number', field=models.CharField(error_messages={'unique': 'Another book already uses this ISBN.'}, max_length=25, unique=True, validators=[library.validators.validate_isbn])),
    ]
