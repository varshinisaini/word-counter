"""
Word Counter
============
Reads a text file and counts words, lines, characters, and unique words.
Handles common exceptions gracefully.

Usage:
    python word_counter.py                        # interactive prompt
    python word_counter.py myfile.txt             # direct argument
    python word_counter.py myfile.txt --top 10    # show top N frequent words
"""

import sys
import os
import argparse
import string
from collections import Counter


# ─── Core logic ────────────────────────────────────────────────────────────────

def read_file(filepath: str) -> str:
    """
    Read and return the content of a text file.

    Raises:
        FileNotFoundError – if the path does not exist.
        IsADirectoryError – if the path is a directory, not a file.
        PermissionError   – if the process lacks read access.
        UnicodeDecodeError – if the file is not valid UTF-8 text.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"No file found at: '{filepath}'")

    if os.path.isdir(filepath):
        raise IsADirectoryError(f"'{filepath}' is a directory, not a file.")

    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def count_words(text: str) -> dict:
    """
    Analyse text and return a stats dictionary:
        total_words    – every whitespace-separated token
        unique_words   – distinct lowercase words (punctuation stripped)
        total_lines    – number of lines (including blank lines)
        non_blank_lines– lines with at least one non-whitespace character
        total_chars    – total character count (including whitespace)
        chars_no_space – character count excluding whitespace
        word_freq      – Counter of cleaned lowercase words
    """
    lines       = text.splitlines()
    raw_tokens  = text.split()                    # split on any whitespace

    # Strip punctuation from each token and lowercase for frequency analysis
    table       = str.maketrans("", "", string.punctuation)
    clean_words = [t.translate(table).lower() for t in raw_tokens if t.translate(table)]

    return {
        "total_words":     len(raw_tokens),
        "unique_words":    len(set(clean_words)),
        "total_lines":     len(lines),
        "non_blank_lines": sum(1 for l in lines if l.strip()),
        "total_chars":     len(text),
        "chars_no_space":  len(text.replace(" ", "").replace("\n", "").replace("\t", "")),
        "word_freq":       Counter(clean_words),
    }


# ─── Display ───────────────────────────────────────────────────────────────────

BORDER = "─" * 52

def print_results(filepath: str, stats: dict, top_n: int = 0):
    """Print a formatted results table to stdout."""
    filename = os.path.basename(filepath)
    size_kb  = os.path.getsize(filepath) / 1024

    print(f"\n{'':>2}{BORDER}")
    print(f"  📄  {filename}  ({size_kb:.1f} KB)")
    print(f"  {BORDER}")

    rows = [
        ("Total words",          stats["total_words"]),
        ("Unique words",         stats["unique_words"]),
        ("Total lines",          stats["total_lines"]),
        ("Non-blank lines",      stats["non_blank_lines"]),
        ("Total characters",     stats["total_chars"]),
        ("Characters (no space)",stats["chars_no_space"]),
    ]

    for label, value in rows:
        print(f"  {label:<28} {value:>10,}")

    if top_n > 0:
        print(f"\n  Top {top_n} most frequent words")
        print(f"  {BORDER}")
        for rank, (word, freq) in enumerate(stats["word_freq"].most_common(top_n), 1):
            bar = "█" * min(freq, 30)            # simple ASCII bar (capped at 30)
            print(f"  {rank:>2}. {word:<20} {freq:>5,}  {bar}")

    print(f"  {BORDER}\n")


# ─── Exception handling wrapper ────────────────────────────────────────────────

def analyse_file(filepath: str, top_n: int = 0) -> bool:
    """
    Orchestrate reading → counting → printing.
    Returns True on success, False on any handled error.
    """
    try:
        print(f"\n  Reading '{filepath}'…")
        text  = read_file(filepath)
        stats = count_words(text)
        print_results(filepath, stats, top_n)
        return True

    except FileNotFoundError as e:
        print(f"\n  ✗  File not found     – {e}")
    except IsADirectoryError as e:
        print(f"\n  ✗  Path is a directory – {e}")
    except PermissionError as e:
        print(f"\n  ✗  Permission denied  – {e}")
    except UnicodeDecodeError:
        print(f"\n  ✗  Cannot decode '{filepath}' as UTF-8. Is it a binary file?")
    except OSError as e:
        print(f"\n  ✗  OS error            – {e}")

    return False


# ─── Demo helper ───────────────────────────────────────────────────────────────

def create_demo_file(path: str = "sample.txt"):
    """Write a short demo file so first-time users have something to count."""
    content = """\
Python is a high-level, general-purpose programming language.
Its design philosophy emphasises code readability with the use of significant indentation.

Python is dynamically typed and garbage-collected.
It supports multiple programming paradigms, including structured, object-oriented,
and functional programming.

It is often described as a "batteries included" language due to its comprehensive
standard library. Guido van Rossum began working on Python in the late 1980s as a
successor to the ABC programming language, and it was first released in 1991 as
Python 0.9.0.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  Demo file created → {path}")
    return path


# ─── Entry point ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Count words, lines, and characters in a text file."
    )
    parser.add_argument(
        "filepath",
        nargs="?",
        help="Path to the text file (leave blank to be prompted)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=0,
        metavar="N",
        help="Show the N most frequent words (e.g. --top 10)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Create a sample.txt demo file and analyse it",
    )
    args = parser.parse_args()

    print("\n  ╔══════════════════════════╗")
    print("  ║     Word Counter v1.0    ║")
    print("  ╚══════════════════════════╝")

    # ── Demo mode ──────────────────────────────────────────────────────────────
    if args.demo:
        demo_path = create_demo_file()
        analyse_file(demo_path, top_n=args.top or 5)
        return

    # ── File provided as argument ───────────────────────────────────────────────
    if args.filepath:
        analyse_file(args.filepath, top_n=args.top)
        return

    # ── Interactive mode ────────────────────────────────────────────────────────
    while True:
        print()
        filepath = input("  Enter file path (or 'demo' / 'quit'): ").strip()

        if filepath.lower() in ("quit", "q", "exit"):
            print("  Goodbye!\n")
            break

        if filepath.lower() == "demo":
            demo_path = create_demo_file()
            analyse_file(demo_path, top_n=5)
            continue

        if not filepath:
            print("  Please enter a file path.")
            continue

        top_input = input("  Show top N frequent words? (enter a number or press Enter to skip): ").strip()
        top_n = int(top_input) if top_input.isdigit() else 0

        success = analyse_file(filepath, top_n=top_n)

        again = input("  Analyse another file? (y/n): ").strip().lower()
        if again != "y":
            print("  Goodbye!\n")
            break


if __name__ == "__main__":
    main()
