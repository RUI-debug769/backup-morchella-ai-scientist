# -*- coding: utf-8 -*-
"""Generate keyanlun-revised proposal as Word document using python-docx."""
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

doc = Document()

# ---- Page setup ----
for section in doc.sections:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(2.54)

# ---- Styles ----
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

def add_para(text, bold=False, size=12, align=None, font_name=None, space_after=6, space_before=0, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align:
        p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    if font_name:
        run.font.name = font_name
        run.element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    return p

def add_heading(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.size = Pt(16 if level == 1 else 14)
    run.bold = True
    run.font.name = '黑体'
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    return p

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)
    # Data
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(10)
    return table

# ====== COVER PAGE ======
for _ in range(3):
    doc.add_paragraph()

add_para("附件2-1：", size=12, space_after=12)
add_para("")
add_para("新疆理工学院大学生创新创业训练计划", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, font_name="黑体", space_after=12)
add_para("项目申报表", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, font_name="黑体", space_after=6)
add_para("（创新训练项目）", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

info_items = [
    "推荐学院：\t食品科学与工程学院",
    "项目名称：\t羊肚菌智能干燥与风味品质预测系统研究",
    "项目负责人：\t薛瑞",
    "负责人班级：\t食检25-2",
    "负责人联系电话：\t19817532995",
    "指导教师：\t裴龙英",
    "申报日期：\t2026年4月30日",
    "团队人数：\t5人",
]
for item in info_items:
    add_para(item, size=12, space_after=4)

add_para("", space_after=36)
add_para("新疆理工学院教务处制", align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("填表日期：2026年4月30日", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ====== PAGE 2: BASIC INFO ======
# Project info table
add_table(
    ["项目名称", "羊肚菌智能干燥与风味品质预测系统研究"],
    [],
)
info_table = doc.tables[-1]
# Add more rows
row2 = info_table.add_row()
row2.cells[0].text = "项目所属学科门类"
row2.cells[1].text = "食品科学"
row3 = info_table.add_row()
row3.cells[0].text = "项目类型"
row3.cells[1].text = "创新训练项目"
row4 = info_table.add_row()
row4.cells[0].text = "项目周期"
row4.cells[1].text = "2026年5月至2027年5月"

add_para("")
add_heading("项目简介（100字以内）", 2)
add_para(
    "针对南疆羊肚菌采后易腐、干燥品质不稳定等痛点，本项目基于系统文献分析（检索3340篇，"
    "覆盖Morchella风味化学与DL干燥预测），遵循\"搜→聚→分→验→合\"五步科研方法论，"
    "先以已发表数据完成MVE最小可行验证，再融合热泵-微波联合干燥技术与LSTM时序建模，"
    "实现干燥终点精准判定与风味品质预测，为南疆特色食用菌高值化利用提供技术支撑。",
    indent=True, space_after=12
)

add_heading("申请团队", 2)
add_table(
    ["姓名", "年级", "学号", "所在院系/专业", "联系电话", "备注"],
    [
        ["薛瑞", "2025级", "202504410056", "食品科学与工程学院/食品营养与检验教育", "19817532995", "负责人"],
        ["彭振", "2025级", "202504410083", "食品科学与工程学院/食品营养与检验教育", "18298567325", "成员"],
        ["李庆琳", "2025级", "202504410070", "食品科学与工程学院/食品营养与检验教育", "19719086223", "成员"],
        ["原树雯", "2025级", "202504410048", "食品科学与工程学院/食品营养与检验教育", "19719082259", "成员"],
        ["李香", "2025级", "202504410076", "食品科学与工程学院/食品营养与检验教育", "19719087337", "成员"],
    ]
)

add_para("")
add_table(["指导教师", "裴龙英  单位：新疆理工学院"], [])
doc.add_page_break()

# ====== MAIN CONTENT ======

add_heading("一、申请理由")
add_para(
    "团队成员系统学习了《食品化学》《食品微生物学》等核心课程，掌握了干燥动力学、风味化学、"
    "多糖提取等实验技能。在前期科研训练中，熟练运用热泵干燥机、微波干燥设备、质构仪、电子鼻"
    "（PEN3系统）、HS-GC-IMS等设备，具备Python、MATLAB编程能力及传感器数据采集经验。"
    "团队负责人GPA位列专业前1%，对食品科学与机器学习的学科交叉有浓厚兴趣和快速学习能力。",
    indent=True
)
add_para(
    "前期已获2025年生科赛校级一等奖（乳酸菌发酵羊肚菌对其多糖结构及体外糖脂代谢酶活性的影响），"
    "并已成功利用BP-ANN构建了热风干燥过程中水分含量的实时预测模型（R\xb2=0.9965），"
    "为AI风味预测模型的构建积累了直接经验。",
    indent=True
)
add_para(
    "本项目依托自治区级新疆黑木耳工程技术研究中心，拥有高效液相色谱仪、气相色谱仪、热泵干燥机、"
    "微波干燥设备、质构仪、电子鼻等设备，可满足项目实验需求。本课题结合学校食用菌研究优势与"
    "食品加工技术积累，以系统化科研方法论为框架，用智能化手段解决传统干燥"
    "凭经验、靠感觉的痛点。",
    indent=True
)

# ====== SECTION 2: 项目方案 ======
add_heading("二、项目方案")
add_heading("1、项目研究背景", 2)

# 1.1 GAP ANALYSIS
add_heading("1.1 国内外研究现状与研究空白分析", 2)
add_para(
    "为系统把握研究前沿与避免低水平重复，项目组遵循\"搜→聚→分→验→合\"五步科研方法论，"
    "对Web of Science、Scopus、PubMed及CNKI数据库进行了系统检索（共构建6组英文检索式，"
    "覆盖Morchella风味化学、食用菌干燥ML/DL、食品风味AI预测等维度），合计获取3340篇文献，"
    "经去重与三级分组（①物种/对象→②ML方法→③预测目标），形成结构化文献知识库。",
    indent=True
)

add_para("表1  研究空白交叉分析（基于3340篇系统检索）", bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
add_table(
    ["交叉维度", "Morchella", "Boletus", "食用菌全类", "食品干燥DL", "食品风味ML"],
    [
        ["文献总量", "69", "24", "229", "~500", "~2500"],
        ["+ 风味（target-flavor）", "15", "14", "95", "—", "—"],
        ["+ ML方法", "10", "15", "157", "~200", "~800"],
        ["+ ML + 风味", "2", "12", "76", "—", "~100"],
        ["+ ML + 风味 + 干燥", "1*", "6", "18", "—", "—"],
        ["+ DL（CNN/LSTM/Transformer）", "0", "5", "19", "~50", "~30"],
    ]
)
add_para("* 该篇为2024年基于Random Forest（传统ML）分析干燥温度对羊肚菌挥发性风味代谢物的影响，并非深度学习预测模型。", size=10)
add_para(
    "上述分析揭示了一个明确的研究空白：目前已有大量食用菌干燥风味基础研究（69篇Morchella"
    "相关论文，含15篇风味研究），也有食用菌干燥ML建模工作（牛肝菌干燥风味PLSR预测等12篇），"
    "以及食品干燥领域的深度学习应用（如CNN-LSTM含水率与品质预测）。然而，"
    "Morchella + Deep Learning + Drying + Flavor Prediction的交叉点 = 0篇。"
    "本项目正是填补这一空白的首次尝试。",
    indent=True
)

# Literature review summary
add_para("在此系统文献分析基础上，国内外相关研究进展如下：", indent=True)
add_para(
    "在羊肚菌风味形成机制方面，中国学者通过整合挥发性/非挥发性成分与环境因子，揭示了"
    "羊肚菌的地理风味特征[1-3]。甘肃羊肚菌因高谷氨酸含量呈现鲜味优势，河南样本富含麦芽香"
    "和甜味物质，重庆样本以醛类为标志。代谢网络分析表明，醛类与游离氨基酸显著相关，海拔是"
    "促进醛/酮合成的关键环境因子。六妹羊肚菌（M. sextelata）与进口羊肚菌（M. importuna）"
    "的风味对比显示，后者因更高脂质、碳水化合物及1-辛烯-3-醇含量呈现更突出的蘑菇味[2]。",
    indent=True
)
add_para(
    "在干燥工艺-风味关联方面，真空冷冻干燥（VFD）最大程度保持羊肚菌色泽与质地，但热风-微波"
    "真空联合干燥（HAD-MVD）在更短时间内达到相近品质，且鲜味物质和总香气含量显著高于VFD[7]。"
    "55度干燥时，醛类、烃类及吡嗪类物质增加，同时鲜味相关氨基酸和5-核苷酸含量提升[8]。"
    "2025年发表的广泛靶向代谢组学研究系统鉴定了1419种非挥发性代谢物和270种挥发性代谢物[3]，"
    "为AI建模提供了丰富的数据基础。",
    indent=True
)
add_para(
    "在AI驱动干燥与风味预测方面，DeepLabV3+与LSTM融合的智能系统通过语义分割实时优化"
    "杏鲍菇干燥参数[13]；便携式高光谱成像结合1D-CNN无需预处理即可高精度预测蘑菇水分含量"
    "（Rp\xb2=0.972），优于传统SVMR和PLSR算法[14]。在风味AI领域，Gradient Boosting成功筛选"
    "啤酒中关键风味化合物并通过加标实验验证调控效果[4]；机器学习在食品风味预测与调控方面的"
    "综述系统总结了GC-MS/LC-MS、感官评价与AI融合的最新范式[15-17]。这些他山之石为本项目"
    "提供了可迁移的技术路线。",
    indent=True
)
add_para(
    "综上所述，本项目立足于一个明确的交叉研究空白：现有工作要么聚焦羊肚菌风味化学"
    "（缺少AI预测），要么做出ML干燥预测（不以风味为目标），要么以其他食品为对象做DL风味"
    "预测（不针对羊肚菌）。将三者整合——用系统文献检索定位空白、用MVE验证核心假设、"
    "用DL模型填补空白——构成本项目的核心创新逻辑。",
    indent=True
)

# References
add_heading("参考文献：", 2)
refs = [
    "[1] Zhou X, Li X, Zhang Y, et al. Geographical flavor fingerprinting of morels: integrated analysis of volatile and non-volatile components with environmental drivers across Chinese regions. Food Chemistry, 2025: 146137.",
    "[2] Zhang Y, Li X, Zhao Z, et al. Comprehensive investigation on non-volatile and volatile flavor compounds in the Morchella sextelata and Morchella importuna by UPLC-MS/MS and GC×GC-TOF-MS. Food Chemistry: X, 2023, 20: 100961.",
    "[3] Yi J, Guo H, Cao Z, et al. Widely Targeted Metabolomics of Morchella Sextelata After Hot-Air Drying. Food Science & Nutrition, 2025, 13(9): e70826.",
    "[4] Schreurs M, et al. Predicting and improving complex beer flavor through machine learning. Nature Communications, 2024, 15(1): 2368.",
    "[5] Dagan-Wiener A, et al. BitterPredict, a tool for predicting taste from chemical structure. Scientific Reports, 2017, 7(1): 12074.",
    "[6] Gong Y, Duan D, Fu D, et al. Effects of drying methods on the nutritional, antioxidant capacity and volatile compounds of Morchella sextelata. Food Chemistry: X, 2026, 34: 103674.",
    "[7] Liao Y, Xin M, Dong H, et al. Comparison of different drying processes of Morchella sextelata: Changes in volatile and non-volatile components, color and texture. Food Chemistry: X, 2025, 25: 102220.",
    "[8] Liu T, Wu X, Long W, et al. The effects of different postharvest drying temperatures on the volatile flavor components and non-volatile metabolites of Morchella sextelata. Horticulturae, 2024, 10(8): 812.",
    "[9] Simonic M, et al. Predicting corn moisture content in continuous drying systems using LSTM. Foods, 2025, 14(6): 1051.",
    "[10] Younas S, et al. Multispectral imaging for predicting the water status in mushroom during hot-air dehydration. Journal of Food Science, 2020, 85(4): 903-909.",
    "[11] Ren Y, et al. Terahertz time-domain spectroscopy imaging combined with convolutional LSTM for in-situ moisture prediction. Journal of Food Engineering, 2024, 381: 112183.",
    "[12] Omari A, et al. Drying kinetic and ANN modeling of mushroom drying in microwave-hot air dryer. Journal of Food Process Engineering, 2018, 41(7): e12849.",
    "[13] Guo J, et al. Combining DeepLabV3+ and LSTM for intelligent drying strategy optimization. Computers and Electronics in Agriculture, 2025, 230: 109929.",
    "[14] Yang K, Zhao M, Argyropoulos D. Deep learning driven methodology for the prediction of mushroom moisture content. Smart Agricultural Technology, 2025, 10: 100747.",
    "[15] Gite SS, et al. Exploration of simulated human olfactory system and its integration with machine learning. Trends in Food Science & Technology, 2025, 159: 104977.",
    "[16] Ge X, et al. Machine learning for food flavor prediction and regulation. Journal of Advanced Research, 2025.",
    "[17] Cui Z, et al. Artificial intelligence and food flavor. Comprehensive Reviews in Food Science and Food Safety, 2025, 24(1): e70068.",
    "[18] Wang Z, et al. AI technology in smart drying of foods. Innovative Food Science & Emerging Technologies, 2025, 103: 104052.",
    "[19] Ivanova M, et al. Mathematical modeling of drying kinetics of Morchella esculenta. 2020.",
    "[20] Ji H, et al. Recent advances and application of machine learning in food flavor prediction. Trends in Food Science & Technology, 2023, 138: 738-751.",
    "[21] 孙海斓, 裴龙英, 陈瑶, 等. 基于电子鼻和顶空气相色谱-离子迁移谱分析不同干燥方式对羊肚菌挥发性化合物的影响. 食品工业科技, 2024, 45(07): 261-269.",
]
for ref in refs:
    add_para(ref, size=9, space_after=2)
doc.add_page_break()

# 1.2
add_heading("1.2 项目已有的基础及积累", 2)
add_para("申请人前期在食品风味物质解析、干燥过程智能建模及发酵工艺优化等方面进行了系统研究：", indent=True)

add_heading("1.2.1 食品风味物质精准解析", 2)
add_para(
    "团队成员已熟练运用电子鼻（E-nose）结合顶空气相色谱-离子迁移谱（HS-GC-IMS）等"
    "风味组学技术，成功对羊肚菌等食用菌在不同干燥处理下的挥发性化合物进行了系统鉴定与"
    "对比分析，明确了关键风味物质及其变化规律。已在《食品工业科技》发表相关研究论文[21]，"
    "系统报道了不同干燥方式下羊肚菌菌盖与菌柄中41种挥发性化合物的差异变化规律。",
    indent=True
)

add_heading("1.2.2 干燥过程智能化建模与预测", 2)
add_para(
    "团队在食品干燥动力学与人工智能结合领域积累了丰富经验。已成功利用BP-ANN构建了"
    "热风干燥过程中巴沙鱼片水分含量的实时预测模型（R\xb2=0.9965），验证了ANN在复杂干燥"
    "系统建模中的有效性。在此基础上，团队已初步掌握LSTM时序建模方法，为本项目构建"
    "羊肚菌干燥风味时序预测模型提供了直接的技术储备。",
    indent=True
)

add_heading("1.2.3 多目标工艺优化", 2)
add_para(
    "团队掌握了将实验设计（Box-Behnken）、人工神经网络与全局优化算法（遗传算法）相结合的"
    "研究方法，已应用于黑木耳红枣发酵乳的工艺优化，实现了发酵参数的精准寻优，显著提升了产品品质。"
    "该经验可直接迁移至本项目的干燥工艺参数优化环节。",
    indent=True
)

# 1.3
add_heading("1.3 与本项目有关的研究已取得的成绩", 2)
add_para(
    "本研究依托指导老师正在进行的省级课题开展研究。指导教师长期开展食品加工、风味代谢和"
    "功能活性物质研究，在SCI和北大中文核心收录期刊上发表相关论文10余篇，指导本科生"
    "第一作者发表2篇。",
    indent=True
)
doc.add_page_break()

# ====== 2. 研究目标及内容 ======
add_heading("2、项目研究目标及主要内容", 2)

add_heading("2.1 研究目标", 2)
add_para(
    "基于系统文献空白分析（3340篇文献系统检索验证）与五步科研方法论（搜→聚→分→验→合），"
    "本项目拟构建羊肚菌干燥过程中风味品质演变的深度学习预测模型。",
    indent=True
)
add_para(
    "研究分两阶段推进：(1)验证阶段（MVE）——利用已有发表的羊肚菌干燥风味数据"
    "（Li et al. 2023; Sun et al. 2024），以随机森林/线性回归进行最小可行验证，"
    "确认\"干燥条件→风味变化\"的预测可行性；(2)建模阶段——在MVE验证通过后，基于自主"
    "实验数据，构建LSTM时序预测模型，实现干燥终点风味品质的精准判别。",
    indent=True
)
add_para(
    "具体而言，通过耦合挥发组学（HS-GC-IMS/HS-SPME-GC-MS）高通量检测手段，系统捕获"
    "干燥动力学进程中风味活性化合物的时序变化规律；基于LSTM深度学习框架，建立干燥工艺"
    "参数-风味品质的预测模型，实现对羊肚菌干燥阶段风味优化轨迹的精准判别与动态预报。",
    indent=True
)

# ====== 2.2 研究内容 ======
add_heading("2.2 研究内容（五步法框架下分阶段实施）", 2)

add_heading("阶段一：MVE最小可行验证【验】（2026年5-6月，无需实验成本）", 2)
add_para(
    "在开展大规模实验之前，以零成本验证核心假设的可行性。",
    indent=True
)
add_para(
    "(1) 从已有文献（Li et al. 2023 Food Res. Int.; Sun et al. 2024 食品工业科技; "
    "Gong et al. 2026 Food Chem: X）中提取羊肚菌干燥风味数据（干燥方式、温度、时间"
    "作为输入特征；1-辛烯-3-醇、苯甲醛、己醛、吡嗪类等关键风味化合物的相对含量作为"
    "预测目标）。",
    indent=True
)
add_para(
    "(2) 使用随机森林（Random Forest）和线性回归作为基线模型，以留一法交叉验证评估"
    "预测性能。若关键风味化合物的R\xb2 > 0.6，则核心假设成立，进入阶段二；若R\xb2 < 0.3且"
    "无法通过补充特征改进，则调整研究方向。",
    indent=True
)
add_para("MVE验证的意义：以2天时间和零成本，避免在错误方向上投入6个月实验资源。", bold=True, indent=True)

add_heading("阶段二：羊肚菌风味品质因子的时序性数据收集【搜+聚】（2026年6-9月）", 2)
add_para(
    "在MVE验证通过后，以新鲜羊肚菌（Morchella esculenta）菌伞与菌柄为实验材料，"
    "经标准化切块预处理后，分别实施真空冷冻干燥（VFD，冷阱-50度、真空度10-12 Pa）"
    "与热风干燥（HAD，50度恒温）工艺，按梯度时序采集干燥动力学数据并同步捕获挥发性"
    "化合物样本。",
    indent=True
)
add_para(
    "基于电子鼻（PEN3系统）动态监测气味轮廓演变，结合HS-GC-IMS对挥发性风味物质进行"
    "定性定量解析，通过相对气味活度值（ROAV）筛选关键风味物质。构建融合水分比（MR）、"
    "干燥速率（DR）、挥发性化合物含量及ROAV值的多维时序数据库，并通过主成分分析（PCA）"
    "揭示风味演变规律。",
    indent=True
)

add_heading("阶段三：基于LSTM的风味品质预测模型构建【合】（2026年10月-2027年2月）", 2)
add_para(
    "在数据库构建完成后，基于多维时序数据，构建长短期记忆网络（LSTM）风味品质预测模型。"
    "选择LSTM而非多种模型并行的理由：(1)干燥风味演化本质是时序过程，LSTM天然适配；"
    "(2)团队已有ANN建模经验，LSTM是ANN的时序扩展；(3)食品干燥DL文献中CNN-LSTM是主流"
    "架构[11,13]，有成熟参考。",
    indent=True
)
add_para(
    "输入变量：干燥时间、温度、实时水分比、挥发性化合物前体含量。输出变量：关键风味"
    "化合物（1-辛烯-3-醇、苯甲醛、己醛、吡嗪类等）的预测含量。采用70%训练集/15%验证集"
    "/15%测试集划分策略结合5折交叉验证，以RMSE（目标≤0.04归一化值）和R\xb2为核心性能指标。",
    indent=True
)

# ====== 3. 创新特色 ======
add_heading("3、项目创新特色概述", 2)
add_para(
    "(1) 研究空白填补创新：通过3340篇文献的系统检索与三级分组交叉分析，首次确认"
    "\"Morchella + DL + Drying + Flavor Prediction = 0篇\"的研究空白。本项目是首次将"
    "深度学习应用于羊肚菌干燥风味预测的尝试，从\"经验控制\"跃升为\"数据驱动预测\"。",
    indent=True
)
add_para(
    "(2) 科研方法论创新：遵循\"搜→聚→分→验→合\"五步科研方法论，在实验前以MVE最小"
    "可行验证（零成本、已发表数据）确认核心假设可行性，避免盲目投入。这一方法论驱动的"
    "项目设计思路在大创项目中具有示范意义。",
    indent=True
)
add_para(
    "(3) 研究手段整合创新：将挥发组学（HS-GC-IMS/HS-SPME-GC-MS）高通量检测与LSTM"
    "深度学习时序建模有机耦合，构建从\"干燥微环境\"到\"风味表型\"的可预测映射关系，"
    "为食用菌干燥产业的智能化转型提供技术原型。",
    indent=True
)

# ====== 4. 技术路线 ======
add_heading("4、项目研究技术路线", 2)
add_para(
    "本研究严格遵循\"搜→聚→分→验→合\"五步科研方法论，技术路线如下：",
    indent=True
)
add_para("【搜】系统文献检索（6组检索式，3340篇） → 【聚】Zotero去重建库 → 【分】三级分组交叉分析 → 确认研究空白（Morchella×DL×Drying×Flavor=0）", bold=True, space_after=4)
add_para("【验】MVE最小可行验证：已发表数据 + Random Forest基线模型 → 判定R\xb2 > 0.6 → 进入实验阶段", bold=True, space_after=4)
add_para("【合·图】规划论文图表框架（借鉴顶刊论文图表结构） → 指导数据采集", bold=True, space_after=4)
add_para("【合·文】基于素材库（文字库+图片库）的高效论文写作", bold=True, space_after=8)
add_para(
    "实验路径：羊肚菌样本采集 → 梯度时序干燥（VFD/HAD）→ 多维数据采集"
    "（电子鼻+HS-GC-IMS+理化指标）→ 时序数据库构建 → LSTM模型训练与优化 → "
    "模型验证与可视化 → 论文撰写",
    indent=True
)
doc.add_page_break()

# ====== 5. 研究进度安排 ======
add_heading("5、研究进度安排（修正版：数据先行，模型后建）", 2)
add_table(
    ["阶段", "时间", "主要研究内容"],
    [
        ["MVE验证", "2026.05-06", "(1) 从已发表文献提取羊肚菌干燥风味数据\n(2) 构建Random Forest基线预测模型\n(3) 判定核心假设可行性（R\xb2>0.6通过）\n(4) 若未通过：补充特征或调整假设方向"],
        ["数据库构建", "2026.06-10", "(1) 完成羊肚菌HAD/VFD梯度干燥实验\n(2) 完成电子鼻+HS-GC-IMS挥发性化合物检测\n(3) 构建多维时序数据库（MR+DR+41种VOCs+ROAV）"],
        ["模型训练", "2026.10-2027.02", "(1) 完成LSTM模型架构设计与超参优化\n(2) 完成5折交叉验证与模型性能评估\n(3) 完成风味预测模型可视化"],
        ["论文撰写", "2027.02-04", "(1) 完成研究性论文初稿\n(2) 经内部审稿-修改-投稿"],
        ["结题准备", "2027.05-06", "(1) 整理结题材料\n(2) 准备答辩"],
    ]
)

add_para("")

# ====== 6. 成员分工 ======
add_heading("6、项目组成员分工", 2)
add_table(
    ["序号", "成员", "主要分工"],
    [
        ["1", "薛瑞（负责人）", "项目总体统筹；五步法搜-聚-分执行；MVE建模脚本编写；LSTM模型架构设计与训练；论文主笔"],
        ["2", "彭振", "文献数据提取（WebPlotDigitizer）；数据库构建；Python数据分析"],
        ["3", "李庆琳", "羊肚菌干燥实验执行；HS-GC-IMS仪器操作；挥发性化合物数据采集"],
        ["4", "原树雯", "电子鼻（PEN3）操作与气味轮廓监测；ROAV关键风味物质筛选"],
        ["5", "李香", "多源风味数据整合与标准化处理；PCA分析；实验记录与数据归档"],
    ]
)

add_para("")

# ====== 三、条件 ======
add_heading("三、学校提供条件")
add_para(
    "学校拥有自治区级新疆黑木耳工程技术研究中心和新疆新能源与储能技术重点实验室等平台。"
    "食品科学与工程学院食品分析理化实验室、精密仪器检测实验室和食品微生物实验室等，"
    "具备完善的分析、检测仪器与设备，包括本项目需要用到的电热恒温鼓风干燥箱、真空冷冻"
    "干燥机、料理机、电子天平、电子鼻系统、顶空气相色谱-离子迁移谱（HS-GC-IMS）、"
    "纯水仪、恒温培养箱等仪器设备，可为本项目的顺利实施提供有力支撑。",
    indent=True
)

# ====== 四、预期成果 ======
add_heading("四、预期成果")
add_para("(1) 阐明不同干燥方式（VFD vs HAD）对羊肚菌风味轮廓的差异化影响及关键风味化合物的时序演化规律。", indent=True)
add_para("(2) 构建基于LSTM的羊肚菌干燥过程风味品质预测模型，R\xb2≥0.85，RMSE≤0.05（归一化值）。", indent=True)
add_para("(3) 发表SCI/中文核心期刊论文1篇（目标期刊：Food Chemistry 或 Computers and Electronics in Agriculture 或 食品工业科技）。", indent=True)
add_para("(4) 形成一套可复制的\"系统文献检索→MVE验证→DL预测建模\"大创项目研究范式。", indent=True)

add_para("")

# ====== 五、经费 ======
add_heading("五、经费预算")
add_table(
    ["支出类型", "计算根据及理由", "金额（元）", "备注"],
    [
        ["出版版面费/专利费", "发表论文或专利费用", "4500", "SCI/核心期刊"],
        ["材料费", "元器件、软硬件测试、原材料、试剂耗材等", "4000", "试剂+耗材+传感器模块"],
        ["资料费", "相关资料打印、复印费", "500", "—"],
        ["差旅费/会议费", "项目调研、参加会议、培训、交流学习", "500", "—"],
        ["其他费用", "根据项目实际开支", "500", "—"],
        ["总计", "", "10000", ""],
    ]
)

add_para("")

# ====== 六-九 ======
add_heading("六、指导教师意见：")
add_para("")
add_para("签名：                    年  月  日")
add_para("")

add_heading("七、专家组评审意见：")
add_table(
    ["评分项目", "内容及分值/评分"],
    [
        ["项目选题（30分）", "项目选题科学、内容新颖、具有挑战性和前景价值，"
         "有助于增强学生创新意识和实践能力，能体现知识创新、技术创新或研究方法创新，"
         "实施手段以实验为主。"],
        ["项目方案（60分）", "项目方案条理清晰，实验设计合理，方法可行，"
         "实验条件能满足项目要求。"],
        ["预期目标（10分）", "预期目标明确。"],
        ["合计", ""],
    ]
)
add_para("")
add_para("专家组成员（至少2位专家）签字：                    年  月  日")
add_para("")

add_heading("八、学院意见：")
add_para("")
add_para("签字（盖章）：                    年  月  日")
add_para("")

add_heading("九、教务处意见：")
add_para("")
add_para("签字（盖章）：                    年  月  日")

# ====== APPENDIX ======
doc.add_page_break()
add_heading("附录：项目设计方法论说明")
add_para(
    "本项目整体设计遵循钟澄教授《科研论》提出的\"搜→聚→分→验→合\"五步科研方法论"
    "（科学出版社，2020），核心原则包括：",
    indent=True
)
principles = [
    "Contribution导向：项目立足于系统文献检索确认的研究空白（Morchella×DL×Drying×Flavor Prediction = 0篇），以填补空白而非排列组合为创新驱动。",
    "做减法：砍掉冗余模型（从多种DL架构精简为LSTM单一主线），砍掉非核心化合物（聚焦5-8个关键风味物质），以大创项目可行规模实现最大科学产出。",
    "行动导向：MVE验证优先于大规模实验——先以零成本验证核心假设，再决定是否投入实验资源。",
    "他山之石：系统检索覆盖羊肚菌以外的食用菌（牛肝菌12篇ML+风味）、食品干燥DL（CNN-LSTM架构）、食品风味AI（Gradient Boosting、电子鼻+XGBoost），将成熟方法迁移至本项目。",
    "以终为始：从目标期刊（Food Chemistry/CEA）和预期论文结构倒推实验设计与数据需求。",
]
for principle in principles:
    add_para("  • " + principle, indent=True, space_after=2)

add_para("")
add_para(
    "本附录旨在向评审专家说明项目设计的底层逻辑与方法论支撑，体现项目设计的系统性与科学性。",
    indent=True
)

# ====== SAVE ======
out_path = r'C:\Users\26404\Desktop\Morchella_AI_Scientist\TAG\proposal_revised.docx'
doc.save(out_path)
print(f'Generated: {out_path}')
print('OK')
