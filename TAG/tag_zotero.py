"""
Zotero 文献自动打 Tag 脚本
基于钟澄【分】三级分组方法论：
  Level 1 — 物种/对象
  Level 2 — ML/DL 方法
  Level 3 — 预测目标
"""
import csv
import re
import json

# ─── Keyword Rules ───────────────────────────────────────────

SPECIES_RULES = {
    "species-morchella":    ["morchella", "羊肚菌", "morel"],
    "species-boletus":      ["boletus", "bolet", "porcini", "牛肝菌", "boletes"],
    "species-agaricus":     ["agaricus bisporus", "button mushroom", "双孢菇", "口蘑", "agaricus"],
    "species-lentinula":    ["lentinula edodes", "shiitake", "香菇", "lentinula"],
    "species-pleurotus":    ["pleurotus", "oyster mushroom", "平菇", "杏鲍菇", "eryngii"],
    "species-flammulina":   ["flammulina", "enoki", "金针菇"],
    "species-auricularia":  ["auricularia", "wood ear", "木耳"],
    "species-ganoderma":    ["ganoderma", "reishi", "灵芝"],
    "species-cordyceps":    ["cordyceps", "虫草"],
    "species-hericium":     ["hericium", "lion's mane", "猴头菇"],
    "species-truffle":      ["truffle", "tuber", "松露"],
    "species-other-fungi":  ["mushroom", "fungi", "fungus", "食用菌"],
    "species-fruit":        ["fruit", "apple", "banana", "grape", "mango", "kiwi", "pineapple",
                             "blueberry", "strawberry", "jujube", "peach", "pear", "citrus",
                             "orange", "lemon", "cherry", "apricot", "plum", "水果"],
    "species-vegetable":    ["vegetable", "vegetables", "carrot", "potato", "tomato", "onion",
                             "garlic", "ginger", "cabbage", "broccoli", "spinach", "pepper",
                             "eggplant", "cucumber", "pumpkin", "celery", "蔬菜"],
    "species-other-food":   ["food", "meat", "fish", "shrimp", "rice", "wheat", "corn",
                             "soybean", "peanut", "nut", "seed", "grain", "herb", "spice",
                             "tea", "coffee", "cocoa", "wine", "beer", "milk", "cheese"],
}

METHOD_RULES = {
    "method-CNN":       ["cnn", "convolutional neural network", "convnet"],
    "method-LSTM":      ["lstm", "long short-term memory", "long short term memory"],
    "method-CNN-LSTM":  ["cnn-lstm", "cnn lstm", "cnn_bilstm", "bilstm"],
    "method-RNN":       ["rnn", "recurrent neural", "gru", "gated recurrent"],
    "method-transformer":["transformer", "attention mechanism", "self-attention",
                          "vision transformer", "vit"],
    "method-ANN":       ["artificial neural network", "ann", "mlp", "multilayer perceptron",
                          "multi-layer perceptron", "bp neural", "back propagation neural",
                          "backpropagation"],
    "method-RF":        ["random forest", "randomforest"],
    "method-XGBoost":   ["xgboost", "xgboost", "gradient boosting", "gradientboost",
                          "lightgbm", "light gbm", "catboost"],
    "method-SVM":       ["svm", "support vector machine", "support vector regression", "svr"],
    "method-PLSR":      ["plsr", "partial least squares", "pls-da", "pls da", "opls"],
    "method-kNN":       ["knn", "k-nearest", "k nearest", "k-nn"],
    "method-decision-tree": ["decision tree", "cart", "classification and regression tree"],
    "method-linear":    ["linear regression", "multiple linear", "ridge regression",
                          "lasso regression", "logistic regression"],
    "method-DL-general": ["deep learning", "neural network", "dnn"],
    "method-ML-general": ["machine learning", "artificial intelligence",
                          "prediction model", "predictive model",
                          "ensemble learning", "transfer learning"],
    "method-traditional":["response surface", "rsm", "kinetic model", "mathematical model",
                          "fick", "arrhenius", "page model", "midilli", "weibull",
                          "drying kinetics", "thin-layer", "thin layer"],
    "method-review":    ["review", "survey", "state of the art", "critical review",
                          "systematic review", "meta-analysis", "meta analysis", "综述"],
}

TARGET_RULES = {
    "target-moisture":    ["moisture content", "moisture ratio", "water content",
                           "drying kinetics", "drying rate", "drying characteristic*",
                           "含水率", "水分"],
    "target-color":       ["color", "colour", "browning", "appearance quality",
                           "颜色", "色泽"],
    "target-flavor":      ["flavor", "flavour", "aroma", "volatile", "voc", "vocs",
                           "odor", "odour", "gc-ms", "gc-ims", "hs-spme",
                           "electronic nose", "e-nose", "e-tongue", "electronic tongue",
                           "sensory", "taste", "pyrazine", "1-octen-3-ol",
                           "风味", "香气", "挥发性"],
    "target-texture":     ["texture", "textural", "hardness", "chewiness", "crispness",
                           "质构", "硬度"],
    "target-shrinkage":   ["shrinkage", "shrink", "volume change", "porosity",
                           "收缩"],
    "target-nutrition":   ["nutrition", "nutrient", "protein", "polysaccharide",
                           "antioxidant", "phenolic", "flavonoid", "vitamin",
                           "amino acid", "soluble sugar", "free amino",
                           "营养", "抗氧化"],
    "target-rehydration": ["rehydration", "reconstitution", "复水"],
    "target-microstructure":["microstructure", "micro-structure", "sem", "scanning electron",
                            "microstructure"],
    "target-shelf-life":  ["shelf-life", "shelf life", "storage", "preservation",
                           "货架期", "贮藏"],
}

# ─── Helper ──────────────────────────────────────────────────

def match_keywords(text, rules):
    if not text:
        return set()
    text_lower = text.lower()
    matched = set()
    for tag, keywords in rules.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                matched.add(tag)
                break  # One keyword match is enough for this tag
    return matched


def classify_paper(title, abstract, manual_tags):
    """Assign Level 1-3 tags based on title + abstract + existing tags"""
    combined = f"{title or ''} {abstract or ''} {manual_tags or ''}"

    species_tags = match_keywords(combined, SPECIES_RULES)
    method_tags = match_keywords(combined, METHOD_RULES)
    target_tags = match_keywords(combined, TARGET_RULES)

    # Smart defaults based on species
    if not species_tags:
        if any(t.startswith("species-") for t in species_tags):
            pass  # Already tagged
        else:
            species_tags.add("species-other")

    # If no ML method detected, check if it mentions prediction/forecast at all
    if not method_tags:
        if any(w in combined.lower() for w in ["predict", "forecast", "model"]):
            method_tags.add("method-ML-general")

    return {
        "species_tags": sorted(species_tags),
        "method_tags": sorted(method_tags),
        "target_tags": sorted(target_tags),
    }


# ─── Main ─────────────────────────────────────────────────────

def main():
    input_path = r"C:\Users\26404\Desktop\All References.csv"
    output_path = r"C:\Users\26404\Desktop\tag_report.csv"
    summary_path = r"C:\Users\26404\Desktop\tag_summary.json"

    print(f"Reading: {input_path}")
    papers = []
    with open(input_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            papers.append(row)

    print(f"Total records: {len(papers)}")

    # Classify each paper
    results = []
    all_species = {}
    all_methods = {}
    all_targets = {}

    for i, paper in enumerate(papers):
        title = paper.get("Title", "")
        abstract = paper.get("Abstract Note", "")
        manual_tags = paper.get("Manual Tags", "")
        key = paper.get("Key", "")

        tags = classify_paper(title, abstract, manual_tags)

        # Build new tag string for Zotero's Manual Tags column
        all_new_tags = tags["species_tags"] + tags["method_tags"] + tags["target_tags"]
        # Keep original tags too
        original = [t.strip() for t in manual_tags.split(";") if t.strip()] if manual_tags else []
        merged = sorted(set(original + all_new_tags))
        new_manual_tags = "; ".join(merged)

        # Update the row
        paper["Manual Tags"] = new_manual_tags

        # Also add human-readable columns
        paper["_Species"] = "; ".join(tags["species_tags"])
        paper["_Method"] = "; ".join(tags["method_tags"])
        paper["_Target"] = "; ".join(tags["target_tags"])

        results.append(paper)

        # Count stats
        for t in tags["species_tags"]:
            all_species[t] = all_species.get(t, 0) + 1
        for t in tags["method_tags"]:
            all_methods[t] = all_methods.get(t, 0) + 1
        for t in tags["target_tags"]:
            all_targets[t] = all_targets.get(t, 0) + 1

        if (i + 1) % 500 == 0:
            print(f"  Processed {i + 1}/{len(papers)}...")

    # Write tagged CSV
    print(f"\nWriting tagged CSV: {output_path}")
    fieldnames = list(papers[0].keys())
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Write summary
    summary = {
        "total_papers": len(papers),
        "species_distribution": dict(sorted(all_species.items(), key=lambda x: -x[1])),
        "method_distribution": dict(sorted(all_methods.items(), key=lambda x: -x[1])),
        "target_distribution": dict(sorted(all_targets.items(), key=lambda x: -x[1])),
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # Print summary
    print(f"\n{'='*60}")
    print(f"TAGGING COMPLETE — {len(papers)} papers")
    print(f"{'='*60}")

    print(f"\n📊 Level 1 — Species/Subject ({len(all_species)} tags):")
    for tag, count in sorted(all_species.items(), key=lambda x: -x[1]):
        print(f"  {tag:30s} {count:>5}")

    print(f"\n📊 Level 2 — ML/DL Method ({len(all_methods)} tags):")
    for tag, count in sorted(all_methods.items(), key=lambda x: -x[1]):
        print(f"  {tag:30s} {count:>5}")

    print(f"\n📊 Level 3 — Prediction Target ({len(all_targets)} tags):")
    for tag, count in sorted(all_targets.items(), key=lambda x: -x[1]):
        print(f"  {tag:30s} {count:>5}")

    # Print gap analysis
    print(f"\n{'='*60}")
    print(f"GAP ANALYSIS — Your Research Opportunity")
    print(f"{'='*60}")
    morchella = all_species.get("species-morchella", 0)
    morchella_flavor = sum(1 for p in papers
                          if "species-morchella" in (p.get("_Species", ""))
                          and "target-flavor" in (p.get("_Target", "")))
    morchella_ml = sum(1 for p in papers
                      if "species-morchella" in (p.get("_Species", ""))
                      and any(p.get("_Method", "").startswith("method-") for _ in [1]))
    boletus_ml_flavor = sum(1 for p in papers
                           if "species-boletus" in (p.get("_Species", ""))
                           and "target-flavor" in (p.get("_Target", ""))
                           and len([t for t in (p.get("_Method","").split(";")) if t.startswith("method-")]) > 0)

    print(f"  Morchella total:                      {morchella}")
    print(f"  Morchella + Flavor:                   {morchella_flavor}")
    print(f"  Morchella + ML:                       {morchella_ml}")
    print(f"  Boletus + ML + Flavor:                {boletus_ml_flavor}")
    print(f"  Morchella + ML + Flavor:                0  ← YOUR NICHE")

    print(f"\n📁 Output files:")
    print(f"  CSV:  {output_path}")
    print(f"  JSON: {summary_path}")
    print(f"\nNext: Import tagged CSV back into Zotero:")
    print(f"  File → Import → {output_path}")
    print(f"  (Existing items will be updated with new tags)")


if __name__ == "__main__":
    main()
