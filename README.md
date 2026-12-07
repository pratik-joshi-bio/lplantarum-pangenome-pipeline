# lplantarum-pangenome-pipeline

Hybrid assembly and pangenome analysis of *Lactiplantibacillus plantarum* to study habitat adaptation across dairy, plant and gut isolates.

**Status:** Week 1 complete (QC and hybrid assembly). Week 2 in progress: quality
assessment (BUSCO) and annotation (Prokka) done. Commands: `scripts/week1_assembly.sh`.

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

  ### Nanopore read-length distribution (raw reads, before filtering)

![Weighted histogram of Nanopore read lengths](docs/figures/nanopore_read_lengths.png)

Most sequenced bases come from 2–3 kb reads (rapid barcoding kit), but a substantial tail of
5–15 kb reads spans the ~5–6 kb rRNA operons. Filtlong retained these longer reads (read N50
4.6 kb → 7.1 kb), which allowed the chromosome to assemble as a single circular contig.

## Assembly
1. Nanopore reads were filtered with Filtlong (min length 1 kb, best 330 Mb kept,
   ~100× coverage). Read N50 increased from 4.6 kb to 7.1 kb.
2. Reads were assembled with Flye (`--nano-hq`).
3. The assembly was polished with Illumina reads using BWA-MEM (`-a`, all alignments)
   and Polypolish.

## Results
| Contig | Length (bp) | Coverage | Circular | Interpretation |
|---|---|---|---|---|
| contig_2 | 3,336,823 | 75× | Yes | Complete chromosome |
| contig_4 | 61,448 | 167× | Yes | Plasmid (~2 copies/cell) |
| contig_5 | 41,369 | 210× | Yes | Plasmid (~3 copies/cell) |
| contig_3 | 55,099 | 187× | No | Likely plasmid, not closed |
| contig_1 | 843 | 788× | No | Mobile element (likely insertion sequence): ~98.5–99.9% identical hits across several Lactobacillaceae species, on plasmids and chromosomes, multi-copy in each genome |

- Total assembly length: 3.50 Mb.
- Plasmid copy number estimated as plasmid coverage ÷ chromosome coverage.
- Polishing increased the chromosome by 9 bp and contig_4 by 2 bp (net +11 bp),
  consistent with correction of Nanopore homopolymer deletions.
- Completeness (BUSCO, lactobacillaceae_odb12.2): 99.2% complete
  (98.3% single-copy, 1.0% duplicated, 0.2% fragmented, 0.6% missing; n = 519).
  Low duplication suggests no contamination.
- Annotation (Prokka): 3,319 protein-coding genes, 16 rRNA, 77 tRNA and 1 tmRNA gene.
  All rRNA operons lie on the complete circular chromosome, confirming the assembly
  resolved these repeats.

## Decisions
- **Hybrid assembly (long-read first, then short-read polishing):** long reads resolve
  repeats and give complete replicons; accurate short reads correct small errors.
- **Flye `--nano-hq`:** reads were prepared with Kit 14 (SQK-RBK114); NanoPlot mean
  quality Q16.4 (~2% error) confirmed high-accuracy mode was appropriate.
- **Filtlong target of ~100× coverage:** more data mainly adds run time; keeping the
  longest, highest-quality reads improved read N50, helping to span repeats.
- **Prediction tested:** with a raw read N50 of 4.6 kb, I expected the chromosome to
  break at ~5–6 kb rRNA operons. It did not: enough reads over 7 kb spanned them.
- **`bwa mem -a`:** reporting all alignments lets Polypolish handle reads in repeats
  instead of relying on one arbitrary placement.
- **BUSCO lineage `lactobacillaceae_odb12.2`:** the most specific dataset containing this
  species. Not `lactobacillus_odb12.2`, because *L. plantarum* was moved to the genus
  *Lactiplantibacillus* in 2020.
- **Prokka for annotation:** Bakta's database download from Zenodo repeatedly stalled.
  Prokka bundles its databases, and its GFF output is directly compatible with Panaroo
  for the pangenome step.

## Tools
All tools were installed with conda; exact versions are in `environment.yml`.
On Apple silicon, recreate it in Intel mode: `CONDA_SUBDIR=osx-64 conda env create -f environment.yml`

## Next steps
- Identify contig_1 with BLAST; check whether contig_3 can be circularised
- Add a read-length / coverage figure
- Wrap all steps in a Nextflow pipeline with Docker containers
- Scale to ~50 public *L. plantarum* genomes for pangenome and phylogenetic analysis
