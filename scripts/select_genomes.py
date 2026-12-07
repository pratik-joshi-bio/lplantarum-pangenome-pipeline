#!/usr/bin/env python3
"""Pick a balanced, reproducible set of genomes: the same number per habitat.

Input : metadata/habitats.tsv
Output: metadata/selected_genomes.tsv and metadata/selected_accessions.txt
"""
import csv
import random
from collections import defaultdict

PER_HABITAT = 12
HABITATS = ["plant", "dairy", "meat_fish", "host_gut"]   # "other" is excluded
SEED = 42                                                # fixed, so the selection can be reproduced

by_habitat = defaultdict(list)
with open("metadata/habitats.tsv", newline="") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        by_habitat[row["habitat"]].append(row)

random.seed(SEED)
selected = []
for habitat in HABITATS:
    pool = sorted(by_habitat[habitat], key=lambda r: r["accession"])   # stable order before sampling
    picked = random.sample(pool, min(PER_HABITAT, len(pool)))
    selected.extend(sorted(picked, key=lambda r: r["accession"]))
    print(f"{habitat:10s}{len(picked):3d} of {len(pool)}")

fields = ["accession", "strain", "isolation_source", "habitat"]
with open("metadata/selected_genomes.tsv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
    writer.writeheader()
    writer.writerows(selected)

with open("metadata/selected_accessions.txt", "w") as f:
    f.write("\n".join(r["accession"] for r in selected) + "\n")

print(f"\nTotal: {len(selected)} genomes -> metadata/selected_genomes.tsv")
