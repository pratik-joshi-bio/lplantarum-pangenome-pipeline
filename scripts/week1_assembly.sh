#!/usr/bin/env bash
# Week 1: QC and hybrid assembly of one L. plantarum isolate
# Run from the repository root, inside the conda env: conda activate wgs
set -euo pipefail

THREADS=8
ILLUMINA=SRR25073487   # paired-end Illumina, 2 x 151 bp
NANOPORE=SRR25073486   # Oxford Nanopore, SQK-RBK114 (Kit 14)

mkdir -p data results/nanoplot results/flye results/assembly
cd data

# 1. Download reads from SRA
#    Illumina streamed fine with fasterq-dump. The Nanopore run timed out when
#    streamed, so it is fetched first with prefetch, then converted locally.
fasterq-dump --split-files --threads 4 "$ILLUMINA"
prefetch "$NANOPORE" --max-size 50G
fasterq-dump --threads 4 "$NANOPORE/$NANOPORE.sra"

# 2. Illumina QC and trimming
fastp -i "${ILLUMINA}_1.fastq" -I "${ILLUMINA}_2.fastq" \
      -o ill_R1.fq -O ill_R2.fq \
      -h ../results/fastp.html -j ../results/fastp.json --thread 4

# 3. Nanopore QC
NanoPlot --fastq "${NANOPORE}.fastq" -o ../results/nanoplot -t 4

# 4. Nanopore filtering: drop reads < 1 kb, keep the best ~330 Mb (~100x)
filtlong --min_length 1000 --keep_percent 90 --target_bases 330000000 \
         "${NANOPORE}.fastq" > nano_filt.fq

# 5. Long-read assembly (high-accuracy mode: mean read quality Q16.4)
flye --nano-hq nano_filt.fq --out-dir ../results/flye --threads "$THREADS"

# 6. Short-read polishing
#    bwa mem -a reports all alignments so Polypolish can handle repeats.
cd ../results/flye
bwa index assembly.fasta
bwa mem -t "$THREADS" -a assembly.fasta ../../data/ill_R1.fq > a1.sam
bwa mem -t "$THREADS" -a assembly.fasta ../../data/ill_R2.fq > a2.sam
polypolish filter --in1 a1.sam --in2 a2.sam --out1 f1.sam --out2 f2.sam
polypolish polish assembly.fasta f1.sam f2.sam > final_assembly.fasta

# 7. Keep the final outputs
cp final_assembly.fasta ../assembly/final_assembly.fasta
cp assembly_info.txt ../assembly/flye_assembly_info.txt
