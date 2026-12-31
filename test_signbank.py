import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from signbank import write_datfile


class DatFileTest(unittest.TestCase):
  def test_one_line_with_seven_fields_per_word(self):
    with TemporaryDirectory() as directory:
      database = Path(directory) / 'nzsl.db'
      output = Path(directory) / 'nzsl.dat'
      with closing(sqlite3.connect(database)) as db:
        db.execute(
          'CREATE TABLE words (gloss, minor, maori, picture, video, handshape, location)'
        )
        db.executemany(
          'INSERT INTO words VALUES (?, ?, ?, ?, ?, ?, ?)',
          [
            ('hot\n', None, 'wera', '', None, 'A', 'face'),
            (
              '  two  words',
              'a\tb\r\nc',
              ' Māori ',
              ' p.png ',
              '\tv.mp4 ',
              ' B\t',
              '\r\n',
            ),
          ],
        )
        db.commit()

      write_datfile(database, output)

      self.assertEqual(
        output.read_text(encoding='utf-8').splitlines(),
        [
          'hot\t\twera\t\t\tA\tface',
          'two  words\ta b c\tMāori\tp.png\tv.mp4\tB\t',
        ],
      )
