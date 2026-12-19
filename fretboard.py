#!/usr/bin/env python3

import itertools
import sys
import os

notes = [
    "A ",
    "A#",
    "B ",
    "C ",
    "C#",
    "D ",
    "D#",
    "E ",
    "F ",
    "F#",
    "G ",
    "G#",
]

sharps_to_flats = {
    "C#": "Db",
    "D#": "Eb",
    "F#": "Gb",
    "G#": "Ab",
    "A#": "Bb",
}

degrees = [
    "1 ",
    "b2",
    "2 ",
    "b3",
    "3 ",
    "4 ",
    "b5",
    "5 ",
    "b6",
    "6 ",
    "b7",
    "7 ",
]

degree_masks = {
    "Chromatic scale"  : 0b111111111111,
#    "Major scale"      : 0b101010110101,
#    "Major pentatonic" : 0b001010010101,
#    "Major 7 chords"   : 0b100010010001,
#    "Dom 7 chords"     : 0b010010010001,
#    "Major 6 chords"   : 0b001010010001,
#    "Suspended chords" : 0b000010100101,
#    "Minor scale"      : 0b010110101101,
#    "Minor pentatonic" : 0b010010101001,
#    "Minor 7 chords"   : 0b010010001001,
#    "Diminished chords": 0b001001001001,
#    "Blues scale"      : 0b010011101001,
#    "Myxolydian mode"  : 0b101010110101,
#    "Dorian mode"      : 0b011010101101,
#    "Phrygian mode"    : 0b010110101011,
#    "Lydian mode"      : 0b101011010101,
#    "Locrian mode"     : 0b010101101011,
#    "Whole tone"       : 0b010101010101,
}

intervals = [
    "P1",
    "m2",
    "M2",
    "m3",
    "M3",
    "P4",
    "TT",
    "P5",
    "m6",
    "M6",
    "m7",
    "M7",
    "P8",
    "m9",
    "M9",
    "m10",
    "M10",
    "P11",
    "TT'",
    "P12",
    "m13",
    "M13",
    "m14",
    "M14",
    "P15",
    "m16",
    "M16",
    "m17",
    "M16",
    "P18",
    "TT''",
    "P19",
    "m20",
    "M20",
    "m21",
    "M21",
    "P22",
]

def note_distance(note_tuple):
    index1 = notes.index(note_tuple[0])
    index2 = notes.index(note_tuple[1])
    diff = index2 - index1
    if diff < 0:
        diff = 12 + diff
    return diff

def print_intervals(note_input):
    distances = [x for x in map(note_distance, zip(note_input, note_input[1:]))]
    if len(distances) == 0:
        return
    all_distances = set()
    while len(distances) > 0:
        acc = 0
        for i in distances:
            acc += i
            all_distances.add(acc)
        del distances[0]
    ordered_distances = [x for x in all_distances]
    ordered_distances.sort()
    named_intervals = [intervals[x] for x in ordered_distances]
    # Ignore the perfect unison here, we're not interested that it is missing
    missing_intervals = [x for x in range(1, ordered_distances[-1]) if x not in ordered_distances]
    missing_names = [intervals[x] for x in missing_intervals]
    print(" Available intervals:  " + " ".join(named_intervals) + f" (total: {len(named_intervals)})")
    print(" Missing ones:         " + " ".join(missing_names))

def fret_header(count):
    result = "     /"
    for i in range(1, count-1):
        result += "-----+"
    result += "-----\\"
    return result

def fret_footer(count):
    result = "     \\"
    for i in range(1, count-1):
        result += "-----+"
    result += "-----/"
    return result


def fret_separator(count):
    result = "     |"
    for i in range(1, count-1):
        result += "-----+"
    result += "-----|"
    return result

def fret_numbers(count):
    result = "     |"
    for i in range (1, count):
        if i <= 9:
            result += f' {i}   |'
        else:
            result += f' {i}  |'
    return result

def notes_per_string(note, count, use_flats=False):
    result = " {}  ".format(note)
    cnotes = itertools.cycle(notes)
    while note != next(cnotes):
        pass
    note = next(cnotes)
    for i in range(1, count):
        if use_flats and '#' in note:
            note = sharps_to_flats[note]
        result += "| {}  ".format(note)
        note = next(cnotes)
    result += "|"
    return result

def degrees_per_string(starting_note, note, count, mask):
    index = note_distance((starting_note, note))
    degree = ''
    cdegrees = itertools.cycle(degrees)

    for i in range(1, index+1):
        degree = next(cdegrees)
        pass

    def masked():
        degree = next(cdegrees)
        if (1 << degrees.index(degree)) & mask:
            return degree
        if degree.startswith('b'):
            return degree
        return "  "

    degree = next(cdegrees) # no mask for open strings
    result = " {}  ".format(degree)
    for i in range(1, count):
        degree = masked()
        result += "| {}  ".format(degree)
    result += "|"
    return result

def root_positions(note, starting_note, count):
    offset = note_distance((note, starting_note))
    positions = []
    fret = offset
    while fret < count:
        positions.append(fret)
        fret += 12
    return positions

def chromatic_degree(starting_note, note, fret):
    index = note_distance((starting_note, note))
    return degrees[(index + fret) % 12]

def condensed_root_view(input, count):
    starting_note = input[0]
    strings = input[::-1]  # full tuning, high to low

    seen = set()
    root_frets = []
    for note in input:  # low to high
        if note in seen:
            continue
        seen.add(note)
        root_frets.append(root_positions(note, starting_note, count)[0])

    print(" Root positions (condensed)")
    for note in strings:
        line = f"{note.strip():>5}    |"
        line += "|    |".join(f" {chromatic_degree(starting_note, note, fret)} " for fret in root_frets)
        line += "|"
        print(line)

def degree_at(starting_note, note, fret, mask):
    index = note_distance((starting_note, note))
    degree_index = (index + fret) % 12
    degree = degrees[degree_index]
    if (1 << degree_index) & mask:
        return degree
    if degree.startswith('b'):
        return degree
    return "  "

def position_box(starting_note, string_notes, root_fret, mask, width):
    rows = []
    for note in string_notes:
        cells = [degree_at(starting_note, note, root_fret + f, mask) for f in range(width)]
        rows.append((note, cells))
    return rows

def render_position(title, rows):
    width = len(rows[0][1])
    keep = [c for c in range(width)
            if any(cells[c] != "  " for _, cells in rows)]
    print(" " + title)
    for note, cells in rows:
        line = f"{note.strip():>5} "
        line += "|".join(f" {cells[c]}  " for c in keep)
        line += "|"
        print(line)

def condensed_scale_view(input, count, key, mask):
    starting_note = input[0]
    strings = input[::-1]  # full tuning, high to low

    root_notes = []
    seen = set()
    for note in strings:
        if note in seen:
            continue
        seen.add(note)
        root_notes.append(note)

    print()
    print(" " + key + " (condensed)")
    for note in root_notes:
        root_fret = root_positions(note, starting_note, count)[0]
        rows = position_box(starting_note, strings, root_fret, mask, 5)
        print()
        render_position("root on {} string (fret {})".format(note.strip(), root_fret), rows)

def to_note(candidate):
    candidate = candidate.upper()
    if candidate in notes:
        return candidate
    candidate += " "
    if candidate in notes:
        return candidate
    raise Exception("Unknown note")

def main():
 
    count = 16
    sharp = False
    input = []
    for c in sys.argv[1][::-1]: # read it backwards
        if c == "#":
            sharp = True
            continue
        if sharp:
            c = c + "#"
            sharp = False
        try:
            input.insert(0, to_note(c))
        except:
            pass

    print()
    condensed_root_view(input, count)
    print()

    print(" All notes (sharps)")
    print(fret_header(count))
    print(fret_numbers(count))
    print(fret_separator(count))
    for note in input[::-1]:
        print(notes_per_string(note, count))
    print(fret_footer(count))

    print()
    print(" All notes (flats)")
    print(fret_header(count))
    print(fret_numbers(count))
    print(fret_separator(count))
    for note in input[::-1]:
        print(notes_per_string(note, count, use_flats=True))
    print(fret_footer(count))

    starting_note = input[0]
    for key, mask in degree_masks.items():
        print()
        print(" " + key)
        print(fret_header(count))
        print(fret_numbers(count))
        print(fret_separator(count))
        for note in input[::-1]:
            print(degrees_per_string(starting_note, note, count, mask))
        print(fret_footer(count))

        #condensed_scale_view(input, count, key, mask)

    print()
    print_intervals(input)

if __name__ == "__main__":
    main()
