# Candidate Russian-language training corpora

This is a provenance shortlist, not an instruction to download everything. Each source must be version-pinned, hashed, quality-checked, and reviewed before any text enters the NEXORA training pipeline. The source's dataset-card license is not automatically proof that every underlying work has identical rights.

| Source | Reported terms | Intended role | NEXORA status |
|---|---|---|---|
| [Lev384501/russian_instructions_2_cleaned](https://huggingface.co/datasets/Lev384501/russian_instructions_2_cleaned) | Dataset card and LICENSE declare MIT; cleaned from Den4ikAI/russian_instructions_2, also declared MIT | Modern Russian instruction/QA supplement | Active pinned supplement: immutable file revision `e04fb14`, SHA-256 verified, strict Russian/length filters and deterministic held-out splits; not a pretrained model |
| [Imperius/ru-classic](https://huggingface.co/datasets/Imperius/ru-classic) | Dataset card reports CC0-1.0 and public-domain Russian classical works; about 866 MB of cleaned text | Russian language-model pretraining baseline; historical prose only | Candidate — verify version, source list, and individual work rights before import |
| [PleIAs/Russian-PD](https://huggingface.co/datasets/PleIAs/Russian-PD) | Dataset card describes public-domain works, restricted to pre-1884 titles as of March 2024; about 995 million words | Large-scale Russian pretraining, after quality filtering | Candidate — too large for initial free-tier experiments; verify provenance and exact revision |
| [Russian Wikipedia dataset](https://huggingface.co/datasets/atBuba/ruwiki-dataset) | CC BY-SA 4.0 | Encyclopedic Russian knowledge and language coverage | Conditional — requires attribution and share-alike/legal review before training |
| [OSCAR](https://oscar-project.org/) | Packaging/annotations are CC0; project explicitly says it does not own the extracted source texts | Potential language coverage only if rights are cleared per source | Excluded from automatic training — CC0 packaging does not clear underlying web text |
| [Russian National Corpus](https://ruscorpora.ru/en/page/corpora-datasets/) | Site data is restricted to non-commercial research/education; offline access requires a license agreement | Linguistic evaluation/research only within its terms | Excluded from commercial/product training without a separate written license |

## First experiment recommendation

Start with a small, reviewed slice of ru-classic only after confirming the dataset revision and provenance. It is literary language, not modern conversational Russian, so it must be combined later with independently licensed modern instructional and factual material. Do not treat lower training loss on classic literature as evidence that RIN can chat well.

## Required manifest for every imported document

- Dataset name, exact revision/commit, and download URL
- Per-file SHA-256, byte size, and retrieval date
- License identifier and source-card URL
- Underlying work/source attribution where available
- Language and source/document identifier
- Cleaning, deduplication, and filtering steps
- Rights-review status and reviewer
- Train/validation/test assignment by source group

Never import private chat logs, scraped personal data, unlicensed books, or records whose provenance cannot be established.
