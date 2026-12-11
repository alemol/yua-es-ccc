#!/usr/bin/env python3
"""Consolidate the 35 per-topic TSV files into the YUA-ES-CCC corpus.

Reproduces YUA-ES-CCC v1.0.0 byte for byte from the raw topic files.

Steps
  1. Read the raw files in curriculum order (section s1..s4, topic t1..tN).
  2. Normalize every Maya (YUA) and Spanish (ES) string: Unicode NFC,
     collapse internal whitespace to a single space, strip both ends.
     CRLF and CR line endings are converted to LF.
  3. Drop rows whose YUA or ES side is empty after normalization.
  4. Remove exact duplicate (YUA, ES) pairs across the whole corpus,
     keeping the first occurrence.
  5. Assign each topic file to its communicative context (several topic
     files are merged into one context; see CONTEXTS below) and assign
     sequential identifiers YUAES0000001, YUAES0000002, ...
  6. Write the corpus and the context table as UTF-8 TSV with LF endings.

Usage
  python3 build_corpus.py --raw data/raw --out out_dir [--removed removed.tsv]
"""
import argparse
import csv
import os
import re
import unicodedata

# Context table in release order: (context label, [raw topic files]).
# The context identifier is COMMC + 4-digit position in this list.
CONTEXTS = [
    ("kiiwikil-Mercado", ["s1t1kiiwikil"]),
    ("paarkee-Parque", ["s1t2paarkee"]),
    ("otoch-Casa (acciones, ir y venir)", ["s1t3otoch"]),
    ("kool-Milpa", ["s1t4kool"]),
    ("solaar-Solar", ["s1t5solaar"]),
    ("najilxook-Escuela", ["s1t6najilxook"]),
    ("bixumaankiin-Clima y transcurso del día", ["s1t7bixumaankiin"]),
    ("kaaba-Nombre", ["s2t1kaaba"]),
    ("jaab-Edad (años)", ["s2t2jaab"]),
    ("ujaabilakuxtal-Edad (años de vida)", ["s2t3ujaabilakuxtal"]),
    ("patkaaba-Apodo", ["s2t4patkaaba"]),
    ("siijen-Nacimiento (lugar)", ["s2t5siijen"]),
    ("kiinkaaba-Cumpleaños", ["s2t6kiinkaaba"]),
    ("kaaj-Lugar y procedencia", ["s2t7kaaj", "s2t9taal", "s3t7kaaj"]),
    ("kajakbal-Residencia (dónde vive)", ["s2t8kajakbal"]),
    ("tsokaanbeel-Estado civil (matrimonio)", ["s2t10tsokaanbeel"]),
    ("jatsmaj-Estado civil (separación)", ["s2t11jatsmaj"]),
    ("muulkajakbal-Convivencia (con quién vive)", ["s2t12muulkajakbal"]),
    ("tsiik-Cortesía y saludos", ["s3t1tsiik"]),
    ("taanubin-Despedidas", ["s3t2taanubin"]),
    ("tusbeel-Encargos y peticiones", ["s3t3tusbeel"]),
    ("laaktsil-Familia (parientes)", ["s3t4laaktsil"]),
    ("meyaj-Trabajo y oficios", ["s3t5meyaj"]),
    ("otoch-Casa (descripción)", ["s3t6otoch"]),
    ("xaman-Ubicación y puntos cardinales", ["s3t8xaman"]),
    ("kuxtalil-Costumbres culinarias cotidianas", ["s4t1kuxtalil"]),
    ("tsoolil-Descripción física", ["s4t2tsoolil"]),
    ("maan-Compras", ["s4t3maan"]),
    ("xiimbal-Viajar y desplazamientos", ["s4t4xiimbal"]),
    ("alak-Mascotas y animales domésticos", ["s4t5alak"]),
    ("balche-Fauna local", ["s4t6chiich", "s4t7balche", "s4t8ikel"]),
]

WS = re.compile(r"\s+")


def norm(text):
    return WS.sub(" ", unicodedata.normalize("NFC", text)).strip()


def order_key(stem):
    s, t = re.match(r"s(\d+)t(\d+)", stem).groups()
    return int(s), int(t)


def read_topic(path):
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read().replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    header = lines[0].split("\t")
    if header[:3] != ["Phrase_ID", "YUA", "ES"]:
        raise ValueError(f"{path}: unexpected header {header}")
    for n, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        cols = line.split("\t")
        if len(cols) != 3:
            raise ValueError(f"{path}:{n}: expected 3 columns, got {len(cols)}")
        yield cols[0], cols[1], cols[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", required=True, help="folder with the 35 raw topic TSV files")
    ap.add_argument("--out", required=True, help="output folder")
    ap.add_argument("--removed", help="optional TSV listing removed rows (audit trail)")
    ap.add_argument("--provenance", help="optional TSV mapping each Phrase_ID to its raw file and raw row id")
    args = ap.parse_args()

    file_to_ctx = {}
    for i, (_, files) in enumerate(CONTEXTS, start=1):
        for f in files:
            file_to_ctx[f] = f"COMMC{i:04d}"

    stems = sorted((f[:-4] for f in os.listdir(args.raw) if f.endswith(".tsv")), key=order_key)
    missing = set(file_to_ctx) - set(stems)
    extra = set(stems) - set(file_to_ctx)
    if missing or extra:
        raise SystemExit(f"raw files do not match context table; missing={missing} extra={extra}")

    seen = {}
    corpus, removed = [], []
    for stem in stems:
        for raw_id, yua, es in read_topic(os.path.join(args.raw, stem + ".tsv")):
            yua, es = norm(yua), norm(es)
            if not yua or not es:
                removed.append((raw_id, yua, es, "empty field", ""))
                continue
            key = (yua, es)
            if key in seen:
                removed.append((raw_id, yua, es, "exact duplicate", seen[key]))
                continue
            seen[key] = raw_id
            corpus.append((yua, es, file_to_ctx[stem], stem, raw_id))

    os.makedirs(args.out, exist_ok=True)
    counts = {}
    with open(os.path.join(args.out, "YUA_ES_communicative_contexts_corpus_v1.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("Phrase_ID\tYUA\tES\tCommunicative_Context\n")
        for i, (yua, es, ctx, _, _) in enumerate(corpus, start=1):
            fh.write(f"YUAES{i:07d}\t{yua}\t{es}\t{ctx}\n")
            counts[ctx] = counts.get(ctx, 0) + 1
    with open(os.path.join(args.out, "contexts.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("Context_ID\tCommunicative_Context\tn_phrases\n")
        for i, (label, _) in enumerate(CONTEXTS, start=1):
            cid = f"COMMC{i:04d}"
            fh.write(f"{cid}\t{label}\t{counts.get(cid, 0)}\n")
    if args.provenance:
        with open(args.provenance, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Phrase_ID\tsource_section\tsource_file\traw_id\n")
            for i, (_, _, _, stem, raw_id) in enumerate(corpus, start=1):
                fh.write(f"YUAES{i:07d}\t{stem.split('t')[0]}\t{stem}\t{raw_id}\n")
    if args.removed:
        with open(args.removed, "w", encoding="utf-8", newline="\n") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
            w.writerow(["raw_id", "YUA", "ES", "reason", "kept_raw_id"])
            w.writerows(removed)

    print(f"raw rows read: {len(corpus) + len(removed)}")
    print(f"removed: {len(removed)}  kept: {len(corpus)}  contexts: {len(CONTEXTS)}")


if __name__ == "__main__":
    main()
