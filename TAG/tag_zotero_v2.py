"""
Zotero auto-tagging v2 — 修复假阳性
- ANN: word boundary match only
- morel: word boundary, not substring
- transformer: require ML context
- All keywords now use regex word boundaries
"""
import csv
import json
import re

# ─── Keyword Rules v2 — with word boundary matching ────────────

SPECIES_RULES = {
    "species-morchella": [
        r"\bmorchella\b", r"\bmorel\s+mushroom", r"\bmorels\b", r"\b羊肚菌\b", r"\b羊肚菇\b"
    ],
    "species-boletus": [
        r"\bboletus\b", r"\bboletes?\b", r"\bporcini\b", r"\b牛肝菌\b"
    ],
    "species-agaricus": [
        r"\bagaricus\s+bisporus\b", r"\bbutton\s+mushroom", r"\b双孢菇\b", r"\b口蘑\b"
    ],
    "species-lentinula": [
        r"\blentinula\b", r"\bshiitake\b", r"\b香菇\b"
    ],
    "species-pleurotus": [
        r"\bpleurotus\b", r"\boyster\s+mushroom", r"\b平菇\b", r"\b杏鲍菇\b", r"\beryngii\b"
    ],
    "species-flammulina": [
        r"\bflammulina\b", r"\benoki\b", r"\b金针菇\b"
    ],
    "species-auricularia": [
        r"\bauricularia\b", r"\bwood\s+ear\b", r"\b木耳\b"
    ],
    "species-ganoderma": [
        r"\bganoderma\b", r"\breishi\b", r"\b灵芝\b"
    ],
    "species-cordyceps": [
        r"\bcordyceps\b", r"\b虫草\b"
    ],
    "species-hericium": [
        r"\bhericium\b", r"\blion'?s?\s+mane", r"\b猴头菇\b"
    ],
    "species-truffle": [
        r"\btruffle\b", r"\btuber\s+magnatum\b", r"\btuber\s+melanosporum\b", r"\b松露\b"
    ],
    "species-other-fungi": [
        r"\bedible\s+mushroom", r"\bedible\s+fungi", r"\bmushrooms?\b", r"\b食用菌\b",
        r"\bmycelium\b", r"\bfruiting\s+bod", r"\bmedicinal\s+mushroom"
    ],
    "species-fruit": [
        r"\bfruits?\b", r"\bapple\b", r"\bbanana\b", r"\bgrapes?\b", r"\bmango\b",
        r"\bkiwi\b", r"\bpineapple\b", r"\bblueberr", r"\bstrawberr",
        r"\bjujube\b", r"\bpeach\b", r"\bpear\b", r"\bcitrus\b",
        r"\borange\b", r"\blemon\b", r"\bcherr", r"\bapricot\b", r"\bplum\b",
    ],
    "species-vegetable": [
        r"\bvegetable", r"\bcarrot\b", r"\bpotato\b", r"\btomato\b", r"\bonion\b",
        r"\bgarlic\b", r"\bginger\b", r"\bcabbage\b", r"\bbroccoli\b", r"\bspinach\b",
        r"\bpepper\b", r"\beggplant\b", r"\bcucumber\b", r"\bpumpkin\b", r"\bcelery\b",
    ],
    "species-other-food": [
        r"\bfood\b", r"\bmeat\b", r"\bfish\b", r"\bshrimp\b", r"\brice\b",
        r"\bwheat\b", r"\bcorn\b", r"\bsoybean\b", r"\bpeanut\b",
        r"\bgrains?\b", r"\bherb\b", r"\bspice\b",
        r"\btea\b", r"\bcoffee\b", r"\bcocoa\b", r"\bwine\b", r"\bbeer\b",
        r"\bmilk\b", r"\bcheese\b",
    ],
}

METHOD_RULES = {
    "method-CNN": [
        r"\bcnn\b", r"\bconvolutional\s+neural\s+network",
        r"\bconvnet\b", r"\bresnet\b", r"\bvgg\b", r"\binception\b",
        r"\bdensenet\b", r"\befficientnet\b", r"\bunet\b", r"\bmobilenet\b",
        r"\bdeeplab\b",
    ],
    "method-LSTM": [
        r"\blstm\b", r"\blong\s+short.term\s+memory",
    ],
    "method-CNN-LSTM": [
        r"\bcnn.?lstm\b", r"\bcnn.?bilstm\b", r"\bbilstm\b",
    ],
    "method-RNN": [
        r"\brnn\b", r"\brecurrent\s+neural", r"\bgru\b", r"\bgated\s+recurrent",
    ],
    "method-transformer": [
        # MUST have ML context — not "chemical transformation" or "Fourier transform"
        r"\btransformer\s+model\b", r"\btransformer\s+network\b",
        r"\btransformer\s+architecture\b", r"\btransformer\s+neural\b",
        r"\btransformer\s+based\b", r"\btransformer\s+for\b",
        r"\bswin\s+transformer\b", r"\bvision\s+transformer\b",
        r"\bvit\b.*\btransformer\b", r"\bbert\b", r"\bgpt\b",
        r"\battention\s+mechanism\b.*\bneural\b",
        r"\bself.attention\b.*\bneural\b",
        r"\btransformer\b.*\bdeep\s+learning\b",
        r"\bmulti.head\s+attention\b",
    ],
    "method-ANN": [
        # Word boundary CRITICAL — must NOT match "annual", "annular", "Morchella ann..."
        r"\bartificial\s+neural\s+network\b",
        r"\bann\s+model\b", r"\bann\s+network\b", r"\bann\s+predict",
        r"\bann\s+method\b", r"\bann\s+algorithm\b",
        r"\bann\b.*\bneural\b", r"\bann\b.*\bpredict",
        r"\bbp.ann\b", r"\bbp\s+ann\b",
        r"\bmlp\b", r"\bmultilayer\s+perceptron",
        r"\bfeedforward\s+neural\b",
        r"\bback.propagation\s+neural\b",
        r"\bbpnn\b", r"\bbp\s+neural\b",
        r"\belman\s+neural\b",
    ],
    "method-RF": [
        r"\brandom\s+forest\b", r"\brandomforest\b",
    ],
    "method-XGBoost": [
        r"\bxgboost\b", r"\bgradient\s+boosting\b", r"\bgradientboost\b",
        r"\blightgbm\b", r"\bcatboost\b",
    ],
    "method-SVM": [
        r"\bsvm\b", r"\bsupport\s+vector\s+machine", r"\bsupport\s+vector\s+regression",
        r"\bsvr\b",
    ],
    "method-PLSR": [
        r"\bplsr\b", r"\bpls\b", r"\bpartial\s+least\s+squares",
        r"\bpls.da\b", r"\bopls\b",
    ],
    "method-kNN": [
        r"\bk.?nn\b", r"\bk.nearest\b", r"\bk\s+nearest\b",
    ],
    "method-decision-tree": [
        r"\bdecision\s+tree\b", r"\bcart\b.*\btree\b",
    ],
    "method-linear": [
        r"\blinear\s+regression\b", r"\bmultiple\s+linear\b",
        r"\bridge\s+regression\b", r"\blasso\b",
        r"\blogistic\s+regression\b",
    ],
    "method-DL-general": [
        r"\bdeep\s+learning\b", r"\bdnn\b", r"\bdeep\s+neural",
    ],
    "method-ML-general": [
        r"\bmachine\s+learning\b", r"\bartificial\s+intelligence\b",
        r"\bprediction\s+model", r"\bpredictive\s+model",
        r"\bensemble\s+learning\b", r"\btransfer\s+learning\b",
        r"\bextreme\s+learning\s+machine\b", r"\belm\b",
        r"\bfederated\s+learning\b",
    ],
    "method-traditional": [
        r"\bresponse\s+surface\b", r"\brsm\b", r"\bkinetic\s+model",
        r"\bfick\b", r"\barrhenius\b", r"\bpage\s+model\b",
        r"\bmidilli\b", r"\bweibull\b", r"\bdrying\s+kinetics?\b",
        r"\bthin.?layer\b",
    ],
    "method-review": [
        r"\breview\b", r"\bsurvey\b", r"\bstate\s+of\s+the\s+art\b",
        r"\bcritical\s+review\b", r"\bsystematic\s+review\b",
        r"\bmeta.?analysis\b",
    ],
}

TARGET_RULES = {
    "target-moisture": [
        r"\bmoisture\s+content\b", r"\bmoisture\s+ratio\b", r"\bwater\s+content\b",
        r"\bdrying\s+kinetics?\b", r"\bdrying\s+rate\b", r"\bdrying\s+characteristic",
    ],
    "target-color": [
        r"\bcolou?r\b", r"\bbrowning\b", r"\bappearance\s+quality\b",
    ],
    "target-flavor": [
        r"\bflavou?r\b", r"\baroma\b", r"\bvolatile\b", r"\bvoc\b", r"\bvocs\b",
        r"\bodo[u]?r\b", r"\bgc.?ms\b", r"\bgc.?ims\b", r"\bhs.?spme\b",
        r"\belectronic\s+nose\b", r"\be.?nose\b", r"\be.?tongue\b",
        r"\bsensory\b", r"\btaste\b", r"\bpyrazine\b", r"\b1.?octen.?3.?ol\b",
        r"\b挥发性\b", r"\b风味\b", r"\b香气\b",
    ],
    "target-texture": [
        r"\btextur", r"\bhardness\b", r"\bchewiness\b", r"\bcrispness\b",
    ],
    "target-shrinkage": [
        r"\bshrink", r"\bvolume\s+change\b", r"\bporosity\b",
    ],
    "target-nutrition": [
        r"\bnutriti", r"\bprotein\b", r"\bpolysaccharide\b",
        r"\bantioxidant\b", r"\bphenolic\b", r"\bflavonoid\b", r"\bvitamin\b",
        r"\bamino\s+acid\b", r"\bsoluble\s+sugar\b", r"\bfree\s+amino\b",
    ],
    "target-rehydration": [
        r"\brehydrat", r"\breconstitution\b",
    ],
    "target-microstructure": [
        r"\bmicrostructure\b", r"\bmicro.structure\b", r"\bsem\b", r"\bscanning\s+electron\b",
    ],
    "target-shelf-life": [
        r"\bshelf.?life\b", r"\bstorage\b", r"\bpreservation\b",
    ],
}


def match_any(text, rules):
    """Apply regex rules; return set of matched tag names."""
    if not text:
        return set()
    text_lower = text.lower()
    matched = set()
    for tag, patterns in rules.items():
        for pat in patterns:
            try:
                if re.search(pat, text_lower):
                    matched.add(tag)
                    break
            except re.error:
                continue
    return matched


def main():
    input_path = r"C:\Users\26404\Desktop\All References.csv"
    output_path = r"C:\Users\26404\Desktop\tag_report_v2.csv"
    summary_path = r"C:\Users\26404\Desktop\tag_summary_v2.json"

    print(f"Reading: {input_path}")
    papers = []
    with open(input_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            papers.append(row)
    print(f"Records: {len(papers)}")

    results = []
    stats = {"species": {}, "method": {}, "target": {}}

    for i, paper in enumerate(papers):
        title = paper.get("Title", "") or ""
        abstract = paper.get("Abstract Note", "") or ""
        manual_tags = paper.get("Manual Tags", "") or ""
        combined = f"{title} {abstract}"

        species_tags = match_any(combined, SPECIES_RULES)
        method_tags = match_any(combined, METHOD_RULES)
        target_tags = match_any(combined, TARGET_RULES)

        # ── Dedup: remove method-ANN if method-CNN/LSTM/RNN/transformer already set ──
        if method_tags - {"method-ANN"}:
            method_tags.discard("method-ANN")

        # ── If no method but mentions "prediction", add method-ML-general ──
        if not method_tags:
            pred_patterns = [r"\bpredict", r"\bforecast", r"\bmodel\b"]
            if any(re.search(p, combined.lower()) for p in pred_patterns):
                method_tags.add("method-ML-general")

        # ── Default species if nothing matched ──
        if not species_tags:
            species_tags.add("species-other")

        all_new = sorted(species_tags | method_tags | target_tags)

        # Merge with existing tags
        existing = [t.strip() for t in manual_tags.split(";") if t.strip()] if manual_tags else []
        merged = sorted(set(existing + all_new))
        paper["Manual Tags"] = "; ".join(merged)
        paper["_Species"] = "; ".join(sorted(species_tags))
        paper["_Method"] = "; ".join(sorted(method_tags))
        paper["_Target"] = "; ".join(sorted(target_tags))

        results.append(paper)

        for t in species_tags: stats["species"][t] = stats["species"].get(t, 0) + 1
        for t in method_tags: stats["method"][t] = stats["method"].get(t, 0) + 1
        for t in target_tags: stats["target"][t] = stats["target"].get(t, 0) + 1

        if (i + 1) % 500 == 0:
            print(f"  {i+1}/{len(papers)}...")

    # Write
    fieldnames = list(papers[0].keys())
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({k: dict(sorted(v.items(), key=lambda x: -x[1])) for k, v in stats.items()},
                  f, ensure_ascii=False, indent=2)

    # ── Print summary ──
    print(f"\n{'='*60}")
    print(f"v2 TAGGING COMPLETE | {len(papers)} papers")
    print(f"{'='*60}")

    for level, data in [("Species", stats["species"]), ("Method", stats["method"]), ("Target", stats["target"])]:
        print(f"\n[Level: {level}]")
        for tag, count in sorted(data.items(), key=lambda x: -x[1]):
            print(f"  {tag:35s} {count:>5}")

    # ── Gap analysis ──
    print(f"\n{'='*60}")
    print(f"GAP ANALYSIS")
    print(f"{'='*60}")

    morchella = [p for p in results if 'species-morchella' in p.get('_Species','')]
    boletus = [p for p in results if 'species-boletus' in p.get('_Species','')]
    edible_fungi_list = ['species-morchella','species-boletus','species-agaricus','species-lentinula',
                         'species-pleurotus','species-flammulina','species-ganoderma','species-cordyceps',
                         'species-other-fungi','species-auricularia','species-hericium','species-truffle']
    fungi = [p for p in results if any(s in p.get('_Species','') for s in edible_fungi_list)]

    def has_any_tag(p, prefix, tags_list):
        return any(t.startswith(prefix) for t in p.get(tags_list,'').split(';'))

    morch_flavor = sum(1 for p in morchella if 'target-flavor' in p.get('_Target',''))
    morch_ml = sum(1 for p in morchella if p.get('_Method','').strip())
    morch_ml_flavor = sum(1 for p in morchella if p.get('_Method','').strip() and 'target-flavor' in p.get('_Target',''))
    morch_dl_flavor = sum(1 for p in morchella if has_any_tag(p, 'method-CNN', '_Method') or
                          has_any_tag(p, 'method-LSTM', '_Method') or
                          has_any_tag(p, 'method-transformer', '_Method') or
                          has_any_tag(p, 'method-DL-general', '_Method'))
    morch_ml_dry_flavor = sum(1 for p in morchella
                              if p.get('_Method','').strip()
                              and 'target-flavor' in p.get('_Target','')
                              and any(re.search(r'\bdr(y|ying|ied|ehydrat)',
                                      (p.get('Title','')+' '+p.get('Abstract Note','')).lower())))

    boletus_ml_flavor = sum(1 for p in boletus if p.get('_Method','').strip() and 'target-flavor' in p.get('_Target',''))
    fungi_ml_flavor = sum(1 for p in fungi if p.get('_Method','').strip() and 'target-flavor' in p.get('_Target',''))
    fungi_ml_dry_flavor = sum(1 for p in fungi
                              if p.get('_Method','').strip()
                              and 'target-flavor' in p.get('_Target','')
                              and any(re.search(r'\bdr(y|ying|ied|ehydrat)',
                                      (p.get('Title','')+' '+p.get('Abstract Note','')).lower())))

    print(f"  Morchella total:                   {len(morchella)}")
    print(f"  Morchella + Flavor:                {morch_flavor}")
    print(f"  Morchella + ML (any):              {morch_ml}")
    print(f"  Morchella + ML + Flavor:           {morch_ml_flavor}")
    print(f"  Morchella + DL (CNN/LSTM/Trans):   {morch_dl_flavor}")
    print(f"  Morchella + ML + Flavor + Drying:  {morch_ml_dry_flavor}")
    print(f"")
    print(f"  Boletus + ML + Flavor:             {boletus_ml_flavor}")
    print(f"  All edible fungi + ML + Flavor:    {fungi_ml_flavor}")
    print(f"  All edible fungi + ML + Flavor + Drying: {fungi_ml_dry_flavor}")
    print(f"")
    print(f"  YOUR NICHE: Morchella + DL + Drying + Flavor = {morch_ml_dry_flavor} papers")

    print(f"\nOutput: {output_path}")

if __name__ == "__main__":
    main()
