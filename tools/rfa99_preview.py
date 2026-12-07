# SPDX-FileCopyrightText: 2026 Open Health Technology Foundation contributors
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Stage reviewed RFA99 v1.2 files publicly and the wider core set locally."""

from hashlib import file_digest
from html import escape
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import yaml

PREVIEW = Path(".private/rfa99-preview")
SOURCE = Path("RFA99")
PUBLIC_SOURCE = Path("rfa99-public")
COLLECTION = Path("rfa99/v1.2")
MARKER = "<!-- local rfa99 preview -->"
ATTRIBUTION = ("NHS Information Authority · © Crown Copyright 2001. Contains public sector information licensed under the "
               "[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).")

# Scope of the rights and content review in LICENCE.md. Never glob the supplied distribution.
PUBLIC_PDFS = {  # part: (PDF page count, SHA-256 of the supplied bytes)
    "co": (7, "dcfbdd0debbe55fb5daebf725fffffdede6d21b1cce71a711da4039fbc7293ef"),
    "cs": (8, "c75e28f11a68d31e7ced991cea25d61edda60dbc8e6e903f42c61cbdc045c6fa"),
    "ds": (9, "fc8981648400bd74a6ccf9c8d4127bf59956c7b5b297268bc9b8fb5760fd0589"),
    "pr": (5, "4fa06ce04ca275795387adcb27c105c1feb7e3cf117c416dd8043eee36aec41c"),
    "rm": (7, "554a394395f7d975855fef9a0dc7c634d36f6814cb35075071df9ce153dbcab6"),
    "ss": (1, "0ea352c5f3ea287c6c51b3d68b0ce11c03859e7dee33443eac06e313ed9bd840"),
    "st": (12, "0e941ac60a312c5dc380a9c750373266532dbc32d7781f255dc54d7bacd694df"),
}

# Catalogue order follows contents.doc. The nine Acrobat files run last page first.
FRONT_MATTER = (
    ("contents", "Contents", "contents.doc"),
    ("introduction", "Introduction", "introduc.doc"),
)
PARTS = (
    ("co", "CO - Configuration", "Configuration/co.doc"),
    ("cs", "CS - Confidentiality and Security", "Confidentiality & Security/cs.doc"),
    ("ds", "DS - Data Standards", "Data Standards/ds.doc"),
    ("mi", "MI - Messaging and Information Exchange", "Messaging & Information Exchange/mi.doc"),
    ("pp", "PP - Prescribing and PRODIGY", "Prescribing & Prodigy/pp.doc"),
    ("pr", "PR - Patients Records", "Patient Records/pr.doc"),
    ("rm", "RM - Reporting and MIQUEST", "Reporting & Miquest/rm.doc"),
    ("st", "ST - Supplier Services: Support and Training", "Supplier Services - Support & Training/st.doc"),
    ("ss", "SS - Strategic Statement", "Strategic Statements/ss.doc"),
)
BACK_MATTER = (
    ("annexes", "Accreditation annexes", "annex.doc"),
    ("glossary", "Glossary", "glossary.doc"),
    ("implementation-guidance", "Implementation guidance notes", "ign(1)-General.doc"),
)


def original(relative):
    path = SOURCE / relative
    if any(part.is_symlink() for part in (path, *path.parents)) or not path.is_file():
        raise ValueError(f"Missing or unsafe RFA99 original: {path}")
    return path


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def copy_original(source, target):
    shutil.copyfile(source, target)
    if sha256(source) != sha256(target):
        raise ValueError(f"RFA99 copy does not match the original: {source}")


def reading_pages(pdf, reverse=False):
    text = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True, encoding="utf-8", timeout=30)
    pages = list(enumerate(text.removesuffix("\f").split("\f"), 1))
    if not any(page.strip() for _, page in pages):
        raise ValueError(f"No extractable text: {pdf}")
    return pages[::-1] if reverse else pages


def write_reading_copy(directory, slug, title, links, pages, context):
    lines = [f"# {title}", "", "[RFA99 v1.2 contents](index.md) · Historical specification", "", context, "",
             "Text is extracted for search; use the original to verify wording, tables and figures.", "",
             *(f"- {link}" for link in links)]
    for number, (pdf_page, text) in enumerate(pages, 1):
        lines += ["", f"## Page {number}", "", f"[View this page in the PDF](files/{slug}.pdf#page={pdf_page})", ""]
        lines.append(f"<pre>{escape(text.strip(chr(10)))}</pre>" if text.strip() else "No text extracted on this page.")
    (directory / f"{slug}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f"- [{title}]({slug}.md)"


def stage_document(directory, item, converted, acrobat):
    slug, title, filename = item
    word = original(filename)
    copy_original(word, directory / "files" / f"{slug}.doc")
    links = [f"[Original Word document](files/{slug}.doc) (`{filename}`)"]
    if acrobat:
        pdf = original(f"Acrobat/{slug}.PDF")
        copy_original(pdf, directory / "files" / f"{slug}.pdf")
        links.append(f"[Original Acrobat PDF](files/{slug}.pdf) (`Acrobat/{slug}.PDF`, last page first)")
    else:
        pdf = converted / word.with_suffix(".pdf").name
        shutil.copyfile(pdf, directory / "files" / f"{slug}.pdf")
        links.append(f"[PDF rendered from Word](files/{slug}.pdf) (layout may differ)")
    return write_reading_copy(directory, slug, title, links, reading_pages(pdf, reverse=acrobat),
                              "NHS Information Authority · Local review copy")


def add_public_rfa99(staging):
    directory = staging / COLLECTION
    (directory / "files").mkdir(parents=True)
    lines = ["# RFA99 v1.2", "", "Primary Care Computer Systems - Requirements for Accreditation.", "", ATTRIBUTION, "",
             "Seven of the nine core parts from the supplied edition are available here. These are historical accreditation requirements, not current guidance.",
             "", "## Specification parts", ""]
    for slug, title, _ in PARTS:
        if slug not in PUBLIC_PDFS:
            continue
        pdf = PUBLIC_SOURCE / f"{slug}.pdf"
        page_count, digest = PUBLIC_PDFS[slug]
        if any(part.is_symlink() for part in (pdf, *pdf.parents)) or sha256(pdf) != digest:
            raise ValueError(f"RFA99 source does not match the reviewed original: {pdf}")
        pages = reading_pages(pdf, reverse=True)
        if len(pages) != page_count:
            raise ValueError(f"Unexpected page count in RFA99 PDF: {pdf}")
        copy_original(pdf, directory / "files" / pdf.name)
        lines.append(write_reading_copy(directory, slug, title,
                                        [f"[Original Acrobat PDF](files/{slug}.pdf) (`Acrobat/{slug}.PDF`, last page first)"],
                                        pages, ATTRIBUTION))
    lines += ["", "## Not published", "",
              "Part MI (Messaging and Information Exchange) contains a named third-party contact. Part PP (Prescribing and PRODIGY) carries a separate rights notice. Those parts, the Word files, introductory and supporting documents, and the bundled references remain in the offline collection.",
              "", "See the [NHS England developer library](https://digital.nhs.uk/developer/api-catalogue/nhais-gp-links/nhais-developer-document-library) for related historical messaging specifications.",
              "", "[Back to historical sources](../../historical-sources.md)"]
    (directory / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def add_rfa99(staging):
    historical = staging / "historical-sources.md"
    text = historical.read_text(encoding="utf-8")
    if text.count(MARKER) != 1:
        raise ValueError("Expected one RFA99 preview marker on the historical sources page")
    directory = staging / COLLECTION
    (directory / "files").mkdir(parents=True)
    groups = (("Start here", FRONT_MATTER), ("Specification parts", PARTS), ("Annexes and guidance", BACK_MATTER))
    with TemporaryDirectory(dir=staging.parent, prefix="rfa99-word-") as temp:
        work = Path(temp).resolve()
        profile = work / "profile" / "user"
        profile.mkdir(parents=True)
        (profile / "registrymodifications.xcu").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<oor:items xmlns:oor="http://openoffice.org/2001/registry">'
            '<item oor:path="/org.openoffice.Office.Common/Security/Scripting">'
            '<prop oor:name="DisableMacrosExecution" oor:op="fuse"><value>true</value></prop>'
            '</item></oor:items>', encoding="utf-8")
        subprocess.run(["libreoffice", f"-env:UserInstallation={profile.parent.as_uri()}", "--headless",
                        "--convert-to", "pdf", "--outdir", str(work),
                        *(str(original(name).resolve()) for _, _, name in FRONT_MATTER + BACK_MATTER)],
                       check=True, timeout=120)
        lines = ["# RFA99 v1.2", "", "Primary Care Computer Systems - Requirements for Accreditation. NHS Information Authority.",
                 "", "**Local preview.** This is historical accreditation material, not current guidance. The core Acrobat PDFs carry © Crown Copyright 2001. Bundled reference documents are retained with the supplied originals and are not part of this preview."]
        for heading, items in groups:
            lines += ["", f"## {heading}", ""]
            lines.extend(stage_document(directory, item, work, acrobat=items == PARTS) for item in items)
        (directory / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    public_line = next(line for line in text.splitlines() if MARKER in line)
    historical.write_text(text.replace(public_line, "- [Browse the local reading copies and originals](rfa99/v1.2/index.md)."), encoding="utf-8")


def write_preview_config():
    config = yaml.safe_load(Path("mkdocs.yml").read_text(encoding="utf-8"))
    config.update(docs_dir="source", site_dir="html", site_url="http://127.0.0.1:8031/")
    (PREVIEW / "mkdocs.yml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
