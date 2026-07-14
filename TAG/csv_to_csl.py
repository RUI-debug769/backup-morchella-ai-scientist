"""Convert tag_report_v3.csv to CSL JSON for Zotero import."""
import csv, json

csv_path = r'C:\Users\26404\Desktop\Morchella_AI_Scientist\TAG\tag_report_v3.csv'
json_path = r'C:\Users\26404\Desktop\Morchella_AI_Scientist\TAG\tags_for_zotero.json'

papers = []
with open(csv_path, 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        papers.append(row)

items = []
tagged = 0
for i, p in enumerate(papers):
    title = p.get('Title', '').strip()
    doi = p.get('DOI', '').strip()
    if not doi:
        continue  # skip items without DOI (can't match)

    # Collect tags from all sources
    tags = set()
    for col in ['_Species', '_Method', '_Target']:
        val = p.get(col, '').strip()
        if val:
            for t in val.split(';'):
                t = t.strip()
                if t:
                    tags.add(t)

    # Also keep original tags
    manual = p.get('Manual Tags', '').strip()
    if manual:
        for t in manual.split(';'):
            t = t.strip()
            if t and not t.startswith('_'):
                tags.add(t)

    if not tags:
        continue

    # Detect CSL item type
    item_type = p.get('Item Type', '').strip().lower()
    csl_type = 'article-journal'
    if 'book' in item_type:
        csl_type = 'book'
    elif 'thesis' in item_type:
        csl_type = 'thesis'
    elif 'conference' in item_type:
        csl_type = 'paper-conference'

    # Build CSL JSON entry
    authors_raw = p.get('Author', '')
    author_list = []
    if authors_raw:
        for a in authors_raw.split(';'):
            parts = a.strip().split(',')
            if len(parts) >= 2:
                author_list.append({'family': parts[0].strip(), 'given': parts[1].strip()})
            elif parts:
                author_list.append({'family': parts[0].strip()})

    item = {
        'id': f'item_{i}',
        'type': csl_type,
        'DOI': doi,
    }
    if title:
        item['title'] = title
    if author_list:
        item['author'] = author_list

    year = p.get('Publication Year', '').strip()
    if year:
        try:
            item['issued'] = {'date-parts': [[int(year)]]}
        except ValueError:
            pass

    journal = p.get('Publication Title', '').strip()
    if journal:
        item['container-title'] = journal

    # Tags as semicolon-separated string (CSL JSON keyword field)
    item['keyword'] = '; '.join(sorted(tags))

    items.append(item)
    tagged += 1

# Write CSL JSON
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, indent=2)

print(f"Generated: {json_path}")
print(f"Items with DOI + tags: {tagged}/{len(papers)}")

# Count Morchella
morch_kw = sum(1 for it in items if 'species-morchella' in it.get('keyword', ''))
print(f"Morchella entries: {morch_kw}")
