import sqlite3
import unittest
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from signbank import fetch_gloss_assets, write_datfile


class DatFileTest(unittest.TestCase):
  def setUp(self):
    directory = TemporaryDirectory()
    self.addCleanup(directory.cleanup)
    self.database = Path(directory.name) / 'nzsl.db'
    self.output = Path(directory.name) / 'nzsl.dat'
    with closing(sqlite3.connect(self.database)) as db:
      db.execute(
        'CREATE TABLE words (id PRIMARY KEY, gloss, minor, maori, picture, video, handshape, location)'
      )

  def test_one_line_with_seven_fields_per_word(self):
    words = [
      ('1', 'hot\n', None, 'wera', '', None, 'A', 'face'),
      (
        '2',
        '  two  words',
        'a\tb\r\nc',
        ' Māori ',
        ' p.png ',
        '\tv.mp4 ',
        ' B\t',
        '\r\n',
      ),
    ]
    with closing(sqlite3.connect(self.database)) as db:
      db.executemany('INSERT INTO words VALUES (?, ?, ?, ?, ?, ?, ?, ?)', words)
      db.commit()

    write_datfile(self.database, self.output)

    self.assertEqual(
      self.output.read_text(encoding='utf-8').splitlines(),
      [
        'hot\t\twera\t\t\tA\tface',
        'two  words\ta b c\tMāori\tp.png\tv.mp4\tB\t',
      ],
    )

  def test_words_without_a_gloss_are_left_out(self):
    words = [('1', 'hot'), ('2', ' \t\r\n'), ('3', ''), ('4', None), ('5', 'cold')]
    with closing(sqlite3.connect(self.database)) as db:
      db.executemany('INSERT INTO words (id, gloss) VALUES (?, ?)', words)
      db.commit()

    with redirect_stdout(StringIO()) as printed:
      write_datfile(self.database, self.output)

    self.assertEqual(
      self.output.read_text(encoding='utf-8').splitlines(),
      ['hot\t\t\t\t\t\t', 'cold\t\t\t\t\t\t'],
    )
    for word_id in ['2', '3', '4']:
      self.assertIn(f'WARNING: word {word_id} left out', printed.getvalue())

  def test_picture_name_matches_on_disk_and_in_both_exports(self):
    assets = self.database.parent / 'assets'
    with closing(sqlite3.connect(self.database)) as db:
      db.execute("INSERT INTO words (id, gloss) VALUES ('1', 'hot')")
      db.commit()

    asset = {
      'Gloss': 'hot:1',
      'Video_type': 'main',
      'Videofile': 'https://signbank.example/hot.png',
      'Title': ' Hot.1-2\t3.PNG\n',
      'Version': '0',
    }
    with patch('signbank.fetch_file', return_value=Mock(content=b'png')):
      with redirect_stdout(StringIO()):
        fetch_gloss_assets([asset], self.database, assets)
    write_datfile(self.database, self.output)

    with closing(sqlite3.connect(self.database)) as db:
      picture = db.execute('SELECT picture FROM words').fetchone()[0]
      filename = db.execute('SELECT filename FROM videos').fetchone()[0]
    self.assertEqual(picture, 'hot_1_2 3.png')
    self.assertEqual(filename, picture)
    self.assertEqual(self.output.read_text(encoding='utf-8').split('\t')[3], picture)
    self.assertEqual([path.name for path in assets.iterdir()], [picture])
