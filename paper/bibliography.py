"""Check the manuscript's numbered citations and generate a portable BibTeX bibliography."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json
import re


HERE = Path(__file__).resolve().parent


def article_keys():
    layout = (HERE/"reading.typ").read_text("utf-8")
    parts = layout.split("#let papers = (", 1)[1].split(")", 1)[0]
    keys = re.findall(r'"([a-z]+)"', parts)
    source = (HERE/"main.typ").read_text("utf-8")
    pages = re.findall(r'^#include "([a-z_]+\.typ)"', source, re.MULTILINE)
    if not pages or pages[-1] != "readinglist.typ" or len(pages) != len(set(pages)):
        raise ValueError("Missing main paper references or repeated section")
    body = "\n".join((HERE/name).read_text("utf-8") for name in pages)
    cited = re.findall(r'#citework\("([a-z]+)"\)', body)
    if list(dict.fromkeys(cited)) != keys:
        raise ValueError(f"Check the reading list against citation order {cited}")
    return keys


def verify(references):
    theme = (HERE/"theme.typ").read_text("utf-8")
    contents = (HERE/"report.typ").read_text("utf-8")
    if set(article_keys()) - references.keys():
        raise ValueError("Unknown article reference")
    modules = re.findall(r'^#include "([a-z_]+\.typ)"',contents,re.MULTILINE)
    if not modules or len(modules) != len(set(modules)) or "sources.typ" not in modules:
        raise ValueError("Missing or inconsistent paper structure")
    manuscript = "\n".join((HERE/name).read_text("utf-8") for name in modules if name!="sources.typ")
    used = [key for expression in re.findall(r"#refwork\(([^)]+)\)",manuscript)
            for key in re.findall(r'"([a-z]+)"',expression)]
    order = re.findall(r'"([a-z]+)"',theme.split("#let ids = (")[1].split(")",1)[0])
    if set(used) != references.keys() or set(order) != references.keys() or len(order) != len(references):
        raise ValueError(f"Unknown or uncited sources: {set(used) ^ references.keys()}")
    if len({v["url"] for v in references.values()}) != len(references):
        raise ValueError("Duplicate reference URL")
    for key,row in references.items():
        if not row["authors"] or not row["title"] or not re.fullmatch(r"\d{4}",row["year"]):
            raise ValueError("Incomplete reference "+key)
        if "source" not in row:
            expected = f'https://arxiv.org/abs/{row["arxiv"]}{row["version"]}'
            if row["url"] != expected or not re.fullmatch(r"\d{4}\.\d{5}v\d+",row["arxiv"]+row["version"]):
                raise ValueError("Unpinned preprint "+key)
        if re.search(r"[{}%$&\\\s]",row["url"]) or urlsplit(row["url"]).scheme != "https":
            raise ValueError("Missing public source "+key)
    return order


def escape(value):
    if re.search(r"[{}#%$_\\]",value):
        raise ValueError("Check BibTeX escaping in "+value)
    return value.replace("Ö",r'{\"O}').replace("&",r"\&").replace("’","'").replace("ä",r'{\"a}').replace("ü",r'{\"u}').replace("ó",r"{\'o}")


def entry(key,source):
    kind = "article" if "journal" in source else "inproceedings" if "booktitle" in source else "misc"
    people = source["authors"] + source.get("contributors",[])
    fields = [("author"," and ".join(people)),("title",source["title"]),("year",source["year"])]
    if kind == "misc" and "howpublished" in source:
        fields.append(("howpublished",source["howpublished"]))
    elif kind == "misc":
        fields.extend([("archivePrefix","arXiv"),("eprint",source["arxiv"]+source["version"])])
    for k in ("booktitle","journal","volume","number","pages","doi","url"):
        if k in source:
            fields.append((k,source[k]))
    content = ",\n".join("  "+k+" = {"+("{" if k=="title" else "")+(v if k == "url" else escape(v))+
                          ("}" if k=="title" else "")+"}" for k,v in fields)
    return "@"+kind+"{"+key+",\n"+content+"\n}"


def build():
    data = json.loads((HERE/"references.json").read_text("utf-8"))
    order = verify(data)
    return "\n\n".join(entry(k,data[k]) for k in order)+"\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--out",type=Path)
    args = cli.parse_args()
    raw = build().encode("utf-8")
    if args.check:
        if raw != (HERE/"references.bib").read_bytes():
            raise ValueError("Different bibliography")
    else:
        with args.out.open("xb") as stream:
            stream.write(raw)
    print(raw.count(b"@"),"cited works in manuscript order")


if __name__ == "__main__":
    main()
