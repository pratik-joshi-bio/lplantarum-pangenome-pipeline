# lplantarum-pangenome-pipeline
## Data
- Organism: *Lactiplantibacillus plantarum*
- Source: *Drosophila melanogaster* gut isolate
- Illumina (paired-end): SRR25073487
- Oxford Nanopore: SRR25073486
- Raw reads are not stored in this repo; download with sra-tools:
  `fasterq-dump --split-files SRR25073487` and `fasterq-dump SRR25073486`

## QC
- Illumina reads (2 × 151 bp, ~4.06 M reads) were checked and filtered with fastp.
- After filtering, 591 Mb remained, giving about 180× coverage of the ~3.3 Mb genome.
- Quality was high (Q30 = 93.6%), and GC content (44.2%) matched the expected value
  for L. plantarum (~44.4%), suggesting no contamination.
