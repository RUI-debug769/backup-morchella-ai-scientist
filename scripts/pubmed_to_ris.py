#!/usr/bin/env python3
"""
pubmed_to_ris.py — PubMed PMID 列表 → Zotero 可导入的 RIS 文件
用法: python scripts/pubmed_to_ris.py --output D:/Zotero/imports/morchella_drying.ris
"""

import sys
import time
from pathlib import Path
from Bio import Entrez

# NCBI 要求提供邮箱
Entrez.email = "user@example.com"  # 请替换为真实邮箱

def fetch_pubmed_metadata(pmids, batch_size=10):
    """批量获取 PubMed 元数据，返回 RIS 条目列表"""
    ris_entries = []
    total = len(pmids)

    for i in range(0, total, batch_size):
        batch = pmids[i:i+batch_size]
        try:
            handle = Entrez.efetch(db="pubmed", id=",".join(batch),
                                   rettype="medline", retmode="xml")
            records = Entrez.read(handle)
            handle.close()

            for article in records.get("PubmedArticle", []):
                ris = medline_to_ris(article)
                if ris:
                    ris_entries.append(ris)

            print(f"  [{i+len(batch)}/{total}] done")
            time.sleep(0.35)  # NCBI 限速：3 req/s
        except Exception as e:
            print(f"  Error batch {i}: {e}")
            time.sleep(2)

    return ris_entries


def medline_to_ris(article):
    """将单个 PubMed 记录转为 RIS 格式"""
    try:
        med = article["MedlineCitation"]
        art = med.get("Article", {})
        journal = art.get("Journal", {})

        # --- 作者 ---
        authors = []
        author_list = art.get("AuthorList", [])
        for a in author_list:
            last = a.get("LastName", "")
            fore = a.get("ForeName", "")
            if last:
                authors.append(f"{last}, {fore}")

        # --- 标题 ---
        title = art.get("ArticleTitle", "Untitled")

        # --- 期刊 ---
        journal_title = journal.get("Title", "")
        journal_iso = journal.get("ISOAbbreviation", journal_title)
        pub_date = parse_pub_date(journal.get("JournalIssue", {}).get("PubDate", {}))

        # --- 卷/期/页码 ---
        ji = journal.get("JournalIssue", {})
        vol = ji.get("Volume", "")
        issue = ji.get("Issue", "")
        pages = art.get("Pagination", {}).get("MedlinePgn", "")

        # --- DOI / PMID ---
        pmid = med.get("PMID", "")
        doi = ""
        for eid in art.get("ELocationID", []):
            if eid.attributes.get("EIdType") == "doi":
                doi = str(eid)

        # --- 摘要 ---
        abstract = ""
        abstract_parts = art.get("Abstract", {}).get("AbstractText", [])
        if abstract_parts:
            abstract = " ".join(str(a) for a in abstract_parts)

        # --- 关键词 ---
        keywords = []
        kw_list = med.get("KeywordList", [])
        for kw_group in kw_list:
            for kw in kw_group:
                keywords.append(str(kw))

        # --- 构建 RIS ---
        ris = []
        ris.append("TY  - JOUR")
        for au in authors[:10]:
            ris.append(f"AU  - {au}")
        ris.append(f"TI  - {title}")
        ris.append(f"JO  - {journal_title}")
        if journal_iso:
            ris.append(f"JA  - {journal_iso}")
        ris.append(f"PY  - {pub_date}")
        if vol:
            ris.append(f"VL  - {vol}")
        if issue:
            ris.append(f"IS  - {issue}")
        if pages:
            ris.append(f"SP  - {pages}")
        if doi:
            ris.append(f"DO  - {doi}")
        if pmid:
            ris.append(f"AN  - {pmid}")
            ris.append(f"UR  - https://pubmed.ncbi.nlm.nih.gov/{pmid}")
        if abstract:
            # RIS 有 2048 字节限制，截断摘要
            ris.append(f"AB  - {abstract[:1500]}")
        for kw in keywords[:20]:
            ris.append(f"KW  - {kw}")
        ris.append("DB  - PubMed")
        ris.append("ER  - ")
        return "\n".join(ris)

    except Exception as e:
        print(f"    Parse error: {e}")
        return None


def parse_pub_date(pub_date):
    """解析出版日期"""
    year = pub_date.get("Year", "")
    month = pub_date.get("Month", "")
    # 处理月份（可能是缩写）
    month_map = {"Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05","Jun":"06",
                 "Jul":"07","Aug":"08","Sep":"09","Oct":"10","Nov":"11","Dec":"12"}
    if month in month_map:
        month = month_map[month]
    day = pub_date.get("Day", "01")
    if len(day) == 1:
        day = "0" + day

    if year and month and day:
        return f"{year}/{month}/{day}"
    elif year and month:
        return f"{year}/{month}"
    return str(year) if year else ""


def main():
    import argparse
    parser = argparse.ArgumentParser(description="PubMed → RIS exporter")
    parser.add_argument("--output", default="D:/Zotero/imports/pubmed_export.ris")
    parser.add_argument("--pmids", nargs="+", help="PubMed IDs to export")
    parser.add_argument("--from-file", help="File with one PMID per line")
    args = parser.parse_args()

    # 收集 PMIDs
    pmids = []
    if args.pmids:
        pmids = args.pmids
    elif args.from_file:
        pmids = [l.strip() for l in open(args.from_file) if l.strip()]
    else:
        print("请提供 --pmids 或 --from-file")
        return

    print(f"PubMed -> RIS Exporter")
    print(f"  PMIDs: {len(pmids)}")
    print(f"  Output: {args.output}")

    # 获取并写入
    ris_entries = fetch_pubmed_metadata(pmids)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(ris_entries))

    print(f"\nDone: {len(ris_entries)} RIS records -> {output_path}")
    print(f"   In Zotero: File -> Import -> select this RIS file")
    print(f"   Or double-click the file to open with Zotero")


if __name__ == "__main__":
    main()
