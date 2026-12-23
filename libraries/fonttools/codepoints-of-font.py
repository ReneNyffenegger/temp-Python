#!/usr/bin/env python3
# import argparse
import sys
import unicodedata

from fontTools.ttLib import TTFont


def main():

   font_path = sys.argv[1]

#  parser = argparse.ArgumentParser(
#     description='List Unicode code points mapped by a font file.'
#  )
#  parser.add_argument('font', help='Path to a font file')
#  args = parser.parse_args()

   with TTFont(font_path) as font:
      code_points = {
         code_point
         for table in font['cmap'].tables
         if table.isUnicode()
         for code_point in table.cmap
      }

   for code_point in sorted(code_points):
      name = unicodedata.name(chr(code_point), '<unnamed>')
      print(f'U+{code_point:04X}  {name}')

   print(f'\n{len(code_points)} code points')


if __name__ == '__main__':
   main()
