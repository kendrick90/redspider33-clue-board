"""Reproduce the text decodes from the RedSpider33 clue board. Needs only Python 3.
   python decode.py          the answers
   python decode.py --all    also every wrong answer that was ruled out"""
import math, sys
from functools import reduce
ALL = '--all' in sys.argv

def shift(text, k):
    """Move every letter k places along the alphabet, wrapping round. Leave everything else alone."""
    return ''.join(chr((ord(c) - 65 + k) % 26 + 65) if c.isupper() and c.isascii() else chr((ord(c) - 97 + k) % 26 + 97) if c.islower() and c.isascii() else c for c in text)

def atbash(text):
    """Reversed alphabet: A<->Z, B<->Y, C<->X ..."""
    return ''.join(chr(155 - ord(c)) if 'A' <= c <= 'Z' else chr(219 - ord(c)) if 'a' <= c <= 'z' else c for c in text)

def letter(n):
    """1=A ... 26=Z, wrapping round. 0=Z, -1=Y, -2=X, as 'Key' says."""
    return chr(65 + (n - 1) % 26)

def show(name, code, plain): print(f'\n{name}\n   {code}\n   -> {plain}')

show('Changing: written backwards', 'tnetsisnocni', 'tnetsisnocni'[::-1])
for name, code in (('Different', 'R UVVO ORPV R WLM\'G YVOLMT'), ('Memory', 'R dzmg gl tl yzxp'), ('Help', 'wlmvwrhzkklrmg')):
    show(name + ': reversed alphabet (Atbash)', code, atbash(code))

code = 'xuefqz msmuz, omdqrgxxk'
show('Flee: letters moved along (Caesar)', code, shift(code, -12))
if ALL:
    for k in range(26): print(f'      back {k:2}: {shift(code, -k)}')
code = 'jvvru://hkngdkp.pgv/04o48vv3i9f0vzy8'
show('Fading: letters moved along by 2, digits untouched', code, shift(code, -2))

print('\nVerge: the number cipher taught by "Key"')
WORDS = [[33934], [40432, 37544, 29602, 43320, 32490, 36822, 32490, 44042, 41154], [32490, 30324, 24548, 36822], [38266, 44042, 37544, 47652, 40432, 43320, 37544]]
SHIFTS = [5, 9, 4, 7, 3, 2, 1, 0, 8, 6]
key = reduce(math.gcd, sum(WORDS, []))
print('   largest number that divides every code:', key)
def verge(word, noise): return ''.join(letter(c // key - 2 * SHIFTS[i % 10] - (i + 1) + noise) for i, c in enumerate(word))
for word, noise in zip(WORDS, (25, 25, 12, 16)):
    print(f'   noise {noise}: {verge(word, noise)}')
    if ALL:
        for n in range(1, 27): print(f'      noise {n:2}: {verge(word, n)}')

bits = '01101001 00100000 01100011 01100001 01101110 01110100 00100000 01100100 01101111 00100000 01110100 01101000 01101001 01110011 00100000 01100001 01101110 01111001 01101101 01101111 01110010 01100101'
show('Defeat: binary (ASCII)', bits[:44] + '...', ''.join(chr(int(b, 2)) for b in bits.split()))

NAMES = 'C C# D D# E F F# G G# A A# B'.split()
key_number = lambda note: NAMES.index(note[:-1]) + 12 * int(note[-1])
notes = 'F4 E5 F4 D#5 E5 D5 A5 F4 A#4 D#4'.split()
word = ''.join(letter(key_number(n) - key_number('A3') + 1) for n in notes)
show('Preparation: one letter per piano key, A3 = A', ' '.join(notes), f'{word[:2]} {word[2:4]} {word[4:]}')

MORSE = dict(zip('.- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ..--- .-.-.- -..-.'.split(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ2./'))
read = lambda s: ''.join(MORSE.get(x, '?') for x in s.split())
show('Fading: Morse', *[(s, read(s)) for s in ['.... - - .--. ... -..-. -..-. .. -- --. ..- .-. .-.-.- -.-. --- -- -..-. .- -..-. -- -..- ..--- . --.- .--- -.-']][0])
show('Familiar: Morse in hiss', '- ---   .... . .-.. .-..', read('- ---') + ' ' + read('.... . .-.. .-..'))

print('\nFamiliar, REDACTION code (pattern found, meaning unknown)')
CODE = dict(R=(54, 16), E=(15, 42), D=(4, 66), A=(1, 50), C=(9, 46), T=(80, 18), I=(36, 34), O=(15, 22), N=(28, 48))
for l, (a, b) in CODE.items():
    n = ord(l) - 64
    print(f'   {l} is letter {n:2}: {a:2} = {n:2} x {a // n}   {b:2} = {26 - n:2} x {b // (26 - n)}')
    assert a % n == 0 and b % (26 - n) == 0
