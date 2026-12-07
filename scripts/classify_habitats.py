#!/usr/bin/env python3
"""Group NCBI isolation_source labels into broad habitats using keyword rules.

Input : metadata/lp_attributes.tsv  (accession, strain, attribute name, attribute value)
Output: metadata/habitats.tsv       (accession, strain, isolation_source, habitat)
"""
import csv
import re
from collections import Counter

INFILE = "metadata/lp_attributes.tsv"
OUTFILE = "metadata/habitats.tsv"

# Checked in this order: the first group with a matching keyword wins.
# Host comes first so that "breast milk" or "baby stool" is not called dairy or plant.
RULES = [
    ("host_gut", r"faec|fec(es|al)|stool|gut|intestin|colon|breast|infant|baby|\bfly\b|drosophila|"
                 r"saliva|vagina|\boral\b|human|chicken|pig|piglet|cecum|caecum|rumen|insect|bee\b|honeybee|mouse|rat\b"),
    ("meat_fish", r"sausage|salami|meat|\bham\b|nem chua|fish|pork|nham|beef|turbot"),
    ("dairy", r"milk|cheese|dairy|yog(h)?urt|kefir|curd|butter|koumiss|whey"),
    ("plant", r"sauerkraut|kimchi|pickl|cabbage|cucumber|olive|vegetable|fruit|juice|soy|meju|"
                        r"nuruk|sourdough|dough|\btea\b|cocoa|cassava|silage|grape|wine|plant|leaf|corn|maize|"
                        r"rice|bamboo|radish|pepper|garlic|onion|tomato|carrot|beet|cereal|wheat|flour|millet|sorghum|mawe|berry|orange|tofu|okpei|xiancai"),
]

def classify(label):
    text = label.lower()
    for habitat, pattern in RULES:
        if re.search(pattern, text):
            return habitat
    return "other"

rows = []
with open(INFILE, newline="") as f:
    for record in csv.reader(f, delimiter="\t"):
        if len(record) >= 4 and record[2] == "isolation_source":
            accession, strain, _, source = record[:4]
            rows.append((accession, strain, source, classify(source)))

with open(OUTFILE, "w", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["accession", "strain", "isolation_source", "habitat"])
    writer.writerows(rows)

counts = Counter(r[3] for r in rows)
print(f"Classified {len(rows)} genomes -> {OUTFILE}\n")
for habitat, n in counts.most_common():
    print(f"{habitat:16s}{n}")

print("\nLabels left as 'other' (check these by hand):")
for label, n in Counter(r[2] for r in rows if r[3] == "other").most_common(25):
    print(f"  {n:3d}  {label}")
