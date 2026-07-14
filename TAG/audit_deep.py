import csv, re

papers = []
with open(r'C:\Users\26404\Desktop\tag_report_v2.csv', 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        papers.append(row)

morchella = [p for p in papers if 'species-morchella' in p.get('_Species','')]
non_morch = [p for p in papers if 'species-morchella' not in p.get('_Species','')]

print("=" * 70)
print(f"AUDIT A: Morchella 71 papers — keyword verification")
print("=" * 70)

false_pos = []
for p in sorted(morchella, key=lambda x: x.get('Publication Year','0')):
    title = p.get('Title','')
    abstract = p.get('Abstract Note','') or ''
    full_t = (title + ' ' + abstract).lower()
    year = p.get('Publication Year','')

    has_morch = bool(re.search(r'\bmorchella\b', full_t))
    has_morel_m = bool(re.search(r'\bmorel\s+mushroom', full_t))
    has_morels = bool(re.search(r'\bmorels\b', full_t))
    has_cn = bool(re.search(r'羊肚菌|羊肚菇', full_t))

    if not (has_morch or has_morel_m or has_morels or has_cn):
        false_pos.append(p)
        print(f"\nFALSE POSITIVE [{year}] {title[:120]}")
        # Search full abstract for anything resembling morel/morchella
        found = re.findall(r'\b\w*morchel\w*\b|\b\w*morel\w*\b', full_t)
        print(f"  Matched substrings: {found}")
        print(f"  Abstract (first 200): {abstract[:200]}")

if not false_pos:
    print("OK: All 71 papers verified — each contains 'Morchella', 'morel mushroom', or 'morels'.\n")
else:
    print(f"\nFALSE POSITIVES: {len(false_pos)}/{len(morchella)}\n")

# ─── AUDIT B: False negatives ───
print("=" * 70)
print("AUDIT B: Morchella papers NOT tagged (false negatives)")
print("=" * 70)
missed = []
for p in non_morch:
    t = (p.get('Title','') + ' ' + (p.get('Abstract Note','') or '')).lower()
    if re.search(r'\bmorchella\b', t) or re.search(r'\bmorel\s+mushroom', t):
        missed.append(p)

if missed:
    print(f"FOUND {len(missed)} missed Morchella papers:")
    for p in missed:
        print(f"  [{p.get('Publication Year','')}] {p.get('Title','')[:120]}")
        print(f"    Tagged as: {p.get('_Species','')}")
else:
    print("OK: No Morchella papers missed.\n")

# ─── AUDIT C: Method tag verification on Morchella ───
print("=" * 70)
print("AUDIT C: Method tag accuracy on Morchella papers")
print("=" * 70)

method_issues = 0
for p in morchella:
    title = p.get('Title','')
    abstract = (p.get('Abstract Note','') or '')
    t = (title + ' ' + abstract).lower()
    year = p.get('Publication Year','')
    methods = p.get('_Method','')

    for mt in methods.split(';'):
        mt = mt.strip()
        if not mt:
            continue

        ok = True
        if mt == 'method-ML-general':
            ok = bool(re.search(r'machine learning|artificial intelligence|prediction model|predictive model|ensemble learning|transfer learning|extreme learning|elm\b|federated learning', t))
        elif mt == 'method-RF':
            ok = bool(re.search(r'random forest|randomforest', t))
        elif mt == 'method-CNN':
            ok = bool(re.search(r'\bcnn\b|convolutional neural|convnet|resnet|vgg|inception|densenet|efficientnet|unet|mobilenet|deeplab', t))
        elif mt == 'method-LSTM':
            ok = bool(re.search(r'\blstm\b|long short.term memory', t))
        elif mt == 'method-CNN-LSTM':
            ok = bool(re.search(r'cnn.lstm|cnn.bilstm|bilstm', t))
        elif mt == 'method-transformer':
            ok = bool(re.search(r'transformer model|transformer network|transformer.based|transformer.*neural|attention mechanism.*neural|bert\b|gpt\b|swin transformer|vision transformer', t))
        elif mt == 'method-ANN':
            ok = bool(re.search(r'artificial neural network|ann model|ann network|ann predict|bp.ann|bpnn|mlp\b|multilayer perceptron|feedforward neural|back.propagation neural|elman neural', t))
        elif mt == 'method-PLSR':
            ok = bool(re.search(r'plsr|pls|partial least squares|pls.da|opls', t))
        elif mt == 'method-linear':
            ok = bool(re.search(r'linear regression|multiple linear|ridge regression|lasso|logistic regression', t))
        elif mt == 'method-traditional':
            ok = bool(re.search(r'response surface|rsm\b|kinetic model|fick|arrhenius|page model|midilli|weibull|drying kinetic|thin.layer', t))
        elif mt == 'method-kNN':
            ok = bool(re.search(r'k.nn|k.nearest|k nearest', t))
        elif mt == 'method-XGBoost':
            ok = bool(re.search(r'xgboost|gradient boosting|lightgbm|catboost', t))
        elif mt == 'method-SVM':
            ok = bool(re.search(r'\bsvm\b|support vector', t))
        elif mt == 'method-DL-general':
            ok = bool(re.search(r'deep learning|dnn\b|deep neural', t))
        elif mt == 'method-review':
            ok = True  # review tags are secondary, skip verification
        elif mt == 'method-decision-tree':
            ok = bool(re.search(r'decision tree|cart', t))
        elif mt == 'method-RNN':
            ok = bool(re.search(r'\brnn\b|recurrent neural|gru\b|gated recurrent', t))
        else:
            ok = True

        if not ok:
            method_issues += 1
            print(f"\n  SUSPICIOUS [{year}] {title[:100]}")
            print(f"    Tag: {mt} | All methods: {methods}")

if method_issues == 0:
    print("OK: All method tags verified.\n")
else:
    print(f"\nMethod tag issues: {method_issues}\n")

# ─── AUDIT D: Specific suspicious papers ───
print("=" * 70)
print("AUDIT D: Edge cases — deep inspection")
print("=" * 70)

edge_cases = [
    ('2016', 'Colorado River'),
    ('2023', 'Austral and Subtropical Gyre'),
    ('2024', 'ALS patients'),
    ('2018', 'Four new species'),
    ('2019', 'genus Morchella'),
]

for target_year, target_title in edge_cases:
    for p in morchella:
        year = p.get('Publication Year','')
        title = p.get('Title','')
        if target_year == year and target_title.lower() in title.lower():
            abstract = (p.get('Abstract Note','') or '')
            full = (title + ' ' + abstract).lower()

            # Show why it matched
            for kw in ['morchella', 'morel']:
                for m in re.finditer(r'.{0,40}' + kw + r'.{0,40}', full[:3000]):
                    ctx = m.group(0)
                    if 'morel' in ctx or 'morchella' in ctx:
                        print(f"\n  [{year}] {title[:100]}")
                        print(f"  Matched '{kw}' in: ...{ctx}...")
                        break
            break

print("\n" + "=" * 70)
print("AUDIT COMPLETE")
print("=" * 70)
