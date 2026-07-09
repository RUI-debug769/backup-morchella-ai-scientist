#!/usr/bin/env python3
"""
literature_pipeline.py — 文献自动获取与处理管线
==================================================
用途：多源检索 → 元数据提取 → 去重 → 结构化摘要 → Zotero 同步 → Obsidian 笔记

依赖：pip install requests bibtexparser pyzotero

用法：
  python scripts/literature_pipeline.py --keywords "morchella drying" --max 20
  python scripts/literature_pipeline.py --from-file keywords.txt --days 7
  python scripts/literature_pipeline.py --zotero-sync

keyanlun 定位：五步法【搜】+【聚】
"""

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# ============================================================
# 配置
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_PAPERS = ROOT / "knowledge" / "Papers"
LITERATURE_DIR = ROOT / "literature"
LOGS_DIR = ROOT / "logs"

DEFAULT_KEYWORDS = [
    "Morchella drying",
    "morel mushroom flavor",
    "GC-IMS volatile",
    "HS-SPME-GC-MS mushroom",
    "LC-MS metabolomics food drying",
    "drying kinetics flavor evolution",
    "deep learning food quality prediction",
    "multimodal machine learning food",
    "explainable AI food science",
    "SHAP food quality",
]

# PubMed E-utilities 配置
PUBMED_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
PUBMED_API_KEY = ""  # 可选：填入 NCBI API key 提高限速

# ============================================================
# 文献数据模型
# ============================================================

class Paper:
    """标准化文献记录"""
    def __init__(self, data=None):
        self.title = ""
        self.authors = []
        self.year = ""
        self.journal = ""
        self.doi = ""
        self.pmid = ""
        self.abstract = ""
        self.keywords = []
        self.source = ""          # pubmed / biorxiv / crossref
        self.citekey = ""         # FirstAuthorYear_FirstWord
        self.relevance_score = 0  # 0-10
        self.retrieved_at = datetime.now().isoformat()
        if data:
            self.__dict__.update(data)

    def to_dict(self):
        return self.__dict__

    def generate_citekey(self):
        """生成 citekey: FirstAuthorYear_FirstWord"""
        if self.authors and self.year:
            first = self.authors[0].split()[-1] if self.authors[0] else "Unknown"
            first_word = re.sub(r'[^a-zA-Z]', '', self.title.split()[0]) if self.title else "Untitled"
            self.citekey = f"{first}{self.year}_{first_word}"
        return self.citekey

    def to_markdown(self):
        """生成 Obsidian 兼容的结构化 Markdown"""
        self.generate_citekey()
        authors_str = ", ".join(self.authors[:5])
        if len(self.authors) > 5:
            authors_str += f" et al. ({len(self.authors)} authors)"

        md = f"""---
citekey: "{self.citekey}"
title: "{self.title}"
authors: "{authors_str}"
year: "{self.year}"
journal: "{self.journal}"
doi: "{self.doi}"
pmid: "{self.pmid}"
source: "{self.source}"
tags: [待分类]
retrieved: "{self.retrieved_at}"
---

# {self.title}

## 基本信息
- **作者**：{authors_str}
- **期刊**：{self.journal} ({self.year})
- **DOI**：[{self.doi}](https://doi.org/{self.doi})
- **PubMed**：[PMID:{self.pmid}](https://pubmed.ncbi.nlm.nih.gov/{self.pmid})

## 摘要
{self.abstract if self.abstract else '（待获取）'}

## 研究问题
（待精读后填写）

## 方法
（待精读后填写）

## 关键发现
（待精读后填写）

## 创新点
（待精读后填写）

## 局限
（待精读后填写）

## 可迁移至本项目
（待分析后填写）

## 相关文献
（待建立连接）
"""
        return md


# ============================================================
# PubMed 检索（通过 NCBI E-utilities API）
# ============================================================

def search_pubmed(keywords, max_results=20, days=None):
    """
    通过 PubMed E-utilities 检索文献。
    注意：此函数通过 HTTP 请求 PubMed API，返回 PMID 列表。
    在 Claude Code 环境中，可优先使用 bio-pubmed MCP 工具。
    """
    import urllib.request
    import urllib.parse
    import xml.etree.ElementTree as ET

    query = " OR ".join([f'"{kw}"' for kw in keywords]) if isinstance(keywords, list) else keywords
    if days:
        date_filter = (datetime.now() - timedelta(days=days)).strftime("%Y/%m/%d")
        query = f"({query}) AND (\"{date_filter}\"[Date - Publication] : \"3000\"[Date - Publication])"

    # Step 1: ESearch — 获取 PMID 列表
    params = urllib.parse.urlencode({
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "xml",
        "sort": "relevance",
    })
    if PUBMED_API_KEY:
        params += f"&api_key={PUBMED_API_KEY}"

    url = f"{PUBMED_BASE}/esearch.fcgi?{params}"
    print(f"[PubMed] 检索 URL: {url[:200]}...")

    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            root = ET.fromstring(resp.read())
        pmids = [id_elem.text for id_elem in root.findall(".//Id")]
        total = root.findtext(".//Count")
        print(f"[PubMed] 命中: {total} 篇, 返回前 {len(pmids)} 篇")
    except Exception as e:
        print(f"[PubMed] 检索失败: {e}")
        return []

    if not pmids:
        return []

    # Step 2: EFetch — 获取元数据
    fetch_params = urllib.parse.urlencode({
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
        "rettype": "abstract",
    })
    fetch_url = f"{PUBMED_BASE}/efetch.fcgi?{fetch_params}"

    papers = []
    try:
        with urllib.request.urlopen(fetch_url, timeout=60) as resp:
            fetch_root = ET.fromstring(resp.read())

        for article in fetch_root.findall(".//PubmedArticle"):
            paper = Paper()
            paper.source = "pubmed"

            # PMID
            paper.pmid = article.findtext(".//PMID", "")

            # 标题
            paper.title = article.findtext(".//ArticleTitle", "")

            # 摘要
            abstract_parts = article.findall(".//AbstractText")
            paper.abstract = " ".join([a.text or "" for a in abstract_parts])[:2000]

            # 作者
            for author in article.findall(".//Author"):
                last = author.findtext("LastName", "")
                fore = author.findtext("ForeName", "")
                if last:
                    paper.authors.append(f"{last} {fore}")

            # 期刊
            paper.journal = article.findtext(".//Journal/Title", "")
            paper.year = article.findtext(".//PubDate/Year", "")

            # DOI
            for article_id in article.findall(".//ArticleId"):
                if article_id.get("IdType") == "doi":
                    paper.doi = article_id.text

            paper.generate_citekey()
            papers.append(paper)

    except Exception as e:
        print(f"[PubMed] 获取元数据失败: {e}")

    return papers


# ============================================================
# 去重
# ============================================================

def deduplicate(papers):
    """基于 DOI + PMID + Title 相似度的去重"""
    seen = set()
    unique = []
    for p in papers:
        key = p.doi or p.pmid or p.title.lower()[:100]
        if key not in seen:
            seen.add(key)
            unique.append(p)
    dup_count = len(papers) - len(unique)
    if dup_count:
        print(f"[去重] 移除 {dup_count} 篇重复文献")
    return unique


# ============================================================
# 结构化摘要生成
# ============================================================

def score_relevance(paper, project_keywords):
    """根据标题+摘要与项目关键词的匹配度评分（0-10）"""
    text = (paper.title + " " + paper.abstract).lower()
    score = 0
    for kw in project_keywords:
        if kw.lower() in text:
            score += 2
    return min(score, 10)


# ============================================================
# 文件输出
# ============================================================

def save_papers_to_markdown(papers, output_dir=None):
    """将论文保存为 Obsidian 兼容的 Markdown 文件"""
    if output_dir is None:
        output_dir = KNOWLEDGE_PAPERS
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    saved = []
    for paper in papers:
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', paper.citekey or "untitled")
        filepath = output_dir / f"{safe_name}.md"
        md_content = paper.to_markdown()
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_content)
        saved.append(filepath)
        print(f"[保存] {filepath.name}")

    return saved


def update_literature_matrix(papers, matrix_path=None):
    """更新文献矩阵 Markdown 表"""
    if matrix_path is None:
        matrix_path = LITERATURE_DIR / "literature_matrix.md"
    matrix_path = Path(matrix_path)

    new_entries = []
    for i, p in enumerate(papers, 1):
        rel = "★★★" if p.relevance_score >= 8 else ("★★" if p.relevance_score >= 5 else "★")
        authors_short = p.authors[0].split()[-1] if p.authors else "?"
        entry = f"| {i} | {rel} | {authors_short} | {p.year} | {p.journal} | 待确证 | 待分析 | 待分析 | {p.doi} |"
        new_entries.append(entry)

    # 追加到现有矩阵
    if matrix_path.exists():
        content = matrix_path.read_text(encoding="utf-8")
        insert_pos = content.find("## 引用规范")
        if insert_pos == -1:
            insert_pos = len(content)
        new_section = f"\n## 新增文献（{datetime.now().strftime('%Y-%m-%d')}）\n\n| # | Rel | 引用 | 年 | 期刊 | 技术 | 关系 | DOI |\n|---|-----|------|----|------|------|------|-----|\n"
        new_section += "\n".join(new_entries)
        new_section += "\n"
        content = content[:insert_pos] + new_section + content[insert_pos:]
        matrix_path.write_text(content, encoding="utf-8")

    print(f"[矩阵] 更新文献矩阵：+{len(new_entries)} 条")


def generate_search_report(papers, keywords, output_path=None):
    """生成检索报告"""
    if output_path is None:
        output_path = LOGS_DIR / f"search_report_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report = f"""# 文献检索报告 — {datetime.now().strftime('%Y-%m-%d %H:%M')}

## 检索参数
- 关键词：{keywords}
- 来源：PubMed (E-utilities)
- 命中数：{len(papers)} 篇

## 相关性分布
"""
    high = sum(1 for p in papers if p.relevance_score >= 8)
    mid = sum(1 for p in papers if 5 <= p.relevance_score < 8)
    low = sum(1 for p in papers if p.relevance_score < 5)
    report += f"- ★★★ 高相关 (≥8)：{high} 篇\n"
    report += f"- ★★ 中相关 (5-7)：{mid} 篇\n"
    report += f"- ★ 低相关 (<5)：{low} 篇\n"

    report += "\n## 高相关文献\n\n"
    for p in papers:
        if p.relevance_score >= 8:
            report += f"- **{p.title}** ({p.authors[0].split()[-1] if p.authors else '?'}, {p.year}) — {p.journal} | DOI: {p.doi}\n"

    report += f"\n## 文件产出\n- knowledge/Papers/：{len(papers)} 篇 Markdown 笔记\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"[报告] {output_path}")
    return output_path


# ============================================================
# 主入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="文献自动获取与处理管线（keyanlun 【搜】【聚】）"
    )
    parser.add_argument("--keywords", nargs="+", help="检索关键词")
    parser.add_argument("--from-file", help="从文件读取关键词（一行一个）")
    parser.add_argument("--max", type=int, default=20, help="最大检索数")
    parser.add_argument("--days", type=int, help="仅检索最近 N 天")
    parser.add_argument("--source", default="pubmed", choices=["pubmed"], help="检索源")
    parser.add_argument("--output-dir", help="Markdown 输出目录")
    parser.add_argument("--no-save", action="store_true", help="不保存 Markdown 文件")
    parser.add_argument("--report-only", action="store_true", help="仅生成检索报告")
    parser.add_argument("--query-file", help="JSON文件（来自search-query-generator skill的输出）")
    parser.add_argument("--zotero-sync", action="store_true", help="同步到 Zotero（需配置）")

    args = parser.parse_args()

    # --- 模式1: 使用预构建的优化查询（--query-file）---
    if args.query_file:
        import json
        with open(args.query_file, "r", encoding="utf-8") as f:
            query_data = json.load(f)

        # 提取PubMed查询
        pubmed_card = None
        for card in query_data.get("query_cards", []):
            if card["database"] == "pubmed":
                pubmed_card = card
                break

        if not pubmed_card:
            print("ERROR: No PubMed query card found in query file")
            return

        query_string = pubmed_card["query_string"]
        print(f"[Query File] 使用优化查询: {args.query_file}")
        print(f"  来源: search-query-generator")
        print(f"  评分: {pubmed_card.get('evaluation_score', 'N/A')}")
        print(f"  查询长度: {len(query_string)} chars")

        # 使用优化查询进行检索
        keywords = query_string  # 直接传入完整查询字符串
    # --- 模式2: 简单关键词拼接（原有逻辑）---
    elif args.from_file:
        with open(args.from_file, "r", encoding="utf-8") as f:
            keywords = [line.strip() for line in f if line.strip()]
    elif args.keywords:
        keywords = args.keywords
    else:
        keywords = DEFAULT_KEYWORDS

    print(f"🔬 Morchella AI Scientist — 文献管线启动")
    print(f"   关键词：{keywords}")
    print(f"   最大数量：{args.max}")
    print()

    # Step 1: 检索
    print("=" * 50)
    print("Step 1/4: 检索文献...")
    papers = search_pubmed(keywords, args.max, args.days)

    if not papers:
        print("⚠ 未检索到新文献。")
        return

    # Step 2: 去重
    print("\n" + "=" * 50)
    print("Step 2/4: 去重...")
    papers = deduplicate(papers)

    # Step 3: 评分
    print("\n" + "=" * 50)
    print("Step 3/4: 相关性评分...")
    project_kw = ["morchella", "drying", "flavor", "volatile", "gc-ms", "lc-ms",
                  "metabolomics", "machine learning", "deep learning", "prediction"]
    for p in papers:
        p.relevance_score = score_relevance(p, project_kw)

    papers.sort(key=lambda x: x.relevance_score, reverse=True)

    # 打印摘要
    for i, p in enumerate(papers[:10], 1):
        print(f"  {i:2d}. [{p.relevance_score}/10] {p.title[:80]}... ({p.year})")

    # Step 4: 保存
    if not args.no_save:
        print("\n" + "=" * 50)
        print("Step 4/4: 保存 Markdown + 更新矩阵...")
        save_papers_to_markdown(papers, args.output_dir)
        update_literature_matrix(papers)
        generate_search_report(papers, keywords)

    print(f"\n✅ 完成！处理 {len(papers)} 篇文献。")
    print(f"   下一步：运行 Gap Discovery Agent 分析空白 → knowledge/Ideas/")


if __name__ == "__main__":
    main()
