"""
Convert tag_report_v3.csv to Zotero RDF for import.
Each entry includes DOI + Title for matching, and tags as dc:subject.
"""
import csv

csv_path = r'C:\Users\26404\Desktop\Morchella_AI_Scientist\TAG\tag_report_v3.csv'
rdf_path = r'C:\Users\26404\Desktop\Morchella_AI_Scientist\TAG\tags_for_zotero.rdf'

papers = []
with open(csv_path, 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        papers.append(row)

print(f"Loaded {len(papers)} papers")

rdf_header = '''<?xml version="1.0"?>
<rdf:RDF
 xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
 xmlns:z="http://www.zotero.org/namespaces/export#"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:bib="http://purl.org/net/biblio#"
 xmlns:link="http://purl.org/rss/1.0/modules/link/"
 xmlns:prism="http://prismstandard.org/namespaces/1.2/basic/">
'''

entries = []
for p in papers:
    key = p.get('Key', '').strip()
    title = p.get('Title', '').strip()
    doi = p.get('DOI', '').strip()
    item_type = p.get('Item Type', 'journalArticle').strip()

    # Collect ALL tags from Manual Tags column (which v3 wrote + original kept)
    manual_tags_raw = p.get('Manual Tags', '')
    existing_tags = [t.strip() for t in manual_tags_raw.split(';') if t.strip()]

    # Also ensure species/method/target columns are in there
    for col in ['_Species', '_Method', '_Target']:
        val = p.get(col, '').strip()
        if val:
            for t in val.split(';'):
                t = t.strip()
                if t and t not in existing_tags:
                    existing_tags.append(t)

    if not existing_tags:
        continue

    # Build RDF entry
    tag_lines = '\n'.join(f'    <dc:subject>{t}</dc:subject>' for t in existing_tags)

    doi_line = f'    <dc:identifier>{doi}</dc:identifier>' if doi else ''
    title_line = f'    <dc:title>{title}</dc:title>' if title else ''

    entry = f'''  <rdf:Description>
    <z:itemType>{item_type}</z:itemType>
{title_line}
{doi_line}
{tag_lines}
  </rdf:Description>'''
    entries.append(entry)

rdf_content = rdf_header + '\n'.join(entries) + '\n</rdf:RDF>'

with open(rdf_path, 'w', encoding='utf-8') as f:
    f.write(rdf_content)

print(f"Written: {rdf_path}")
print(f"Entries with tags: {len(entries)}")

# Also generate a quick report
tagged = [p for p in papers if 'species-morchella' in p.get('_Species','')]
print(f"\nMorchella entries: {len(tagged)}")
ml_flav = [p for p in tagged if p.get('_Method','').strip() and 'target-flavor' in p.get('_Target','')]
print(f"Morchella + ML + Flavor: {len(ml_flav)}")
