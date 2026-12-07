# RFA99 v1.2 preservation record

The supplied copy of the NHS Information Authority's *Primary Care Computer Systems - Requirements for Accreditation* is **RFA99 v1.2**, as labelled in `contents.doc` and the core Acrobat PDFs. Those PDFs carry © Crown Copyright 2001 and record generation on 4 February 2002. The precise distribution date and completeness against the original disc have not been verified. The [October 1999 edition cited by the 2000 regulations](https://www.legislation.gov.uk/uksi/2000/2383/made) is not represented by this copy.

## Originals and inventory

The 350 supplied files remain under `RFA99/` with their original bytes, filenames and directory layout. This includes 310 Word `.doc` files, 24 PDFs, 10 text files, three HTML files, two WordPerfect files and one empty internet shortcut. `notavail.doc` is the publisher's notice for references unavailable electronically, not a missing file recovered by this archive. The original tree and local SHA-256 inventory are gitignored. From the repository root, verify the inventory on the workstation where it was recorded:

```sh
sha256sum --check .private/rfa99/sha256sums
```

## Read the core documents

Activate the [docs environment](README.md#local-preview), install LibreOffice and Poppler (`pdftotext`), and run `s/rfa99-preview`. Open the RFA99 collection from **Historical sources**. The preview binds only to loopback and uses `.private/rfa99-preview/`, not the public build tree. `s/rfa99-preview --check` builds without serving.

The preview includes the nine specification parts, contents, introduction, annexes, glossary and implementation guidance. It links to byte-identical Word originals and the nine original Acrobat PDFs. The original Acrobat PDFs are in reverse page order; the reading copies display pages in reading order and link to the corresponding physical PDF page. For the five documents without an Acrobat copy, LibreOffice renders a separate PDF from Word. Text extraction is for discovery, not a verified transcription: use the originals for quotations, diagrams, tables and layout. The bundled references are preserved but not converted or staged.

## Publication

RFA99 is a separate historical collection, not part of the July GP IT Futures implementation reference. The [public collection](https://ohtf.github.io/gp-system-spec/rfa99/v1.2/) includes seven reviewed Acrobat PDFs and searchable reading copies. Git tracks just those seven byte-identical PDFs in `rfa99-public/`; the site rebuilds the reading copies from them with Poppler. The staging code checks each PDF against the recorded SHA-256 of the supplied copy. The full original tree remains untouched and gitignored. See the [rights record](LICENCE.md#rfa99-v12) for exclusions and review requirements.
