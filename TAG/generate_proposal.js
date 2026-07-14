/**
 * 生成 keyanlun 修订版申报书 Word 文档
 * 羊肚菌智能干燥与风味品质预测系统研究
 */
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat,
  HeadingLevel, BorderStyle, WidthType, ShadingType,
  PageNumber, PageBreak, TabStopType, TabStopPosition,
} = require('docx');

// ====== HELPERS ======
const FONT = "SimSun"; const FONT_TITLE = "SimHei";
const SIZE_TITLE = 36; const SIZE_H1 = 28; const SIZE_H2 = 24; const SIZE_BODY = 24; // half-points
const SIZE_TABLE = 21; // 10.5pt for table cells
const PAGE_W = 11906; const PAGE_H = 16838; // A4
const MARGIN = { top: 1440, right: 1440, bottom: 1440, left: 1800 };
const CONTENT_W = PAGE_W - MARGIN.left - MARGIN.right;
const border = { style: BorderStyle.SINGLE, size: 1, color: "000000" };
const borders = { top: border, bottom: border, left: border, right: border };
const cellMargins = { top: 60, bottom: 60, left: 100, right: 100 };

function p(text, opts = {}) {
  const runs = typeof text === 'string' ? [new TextRun({ text, font: FONT, size: opts.size || SIZE_BODY, bold: opts.bold || false, ...(opts.run || {}) })] : text.map(t => t instanceof TextRun ? t : new TextRun({ text: t.text, font: FONT, size: t.size || SIZE_BODY, bold: t.bold || false, ...(t.run || {}) }));
  return new Paragraph({
    spacing: { line: 360, ...(opts.spacing || {}) },
    alignment: opts.alignment || AlignmentType.JUSTIFIED,
    indent: opts.indent,
    children: runs,
    ...(opts.extra || {}),
  });
}

function heading(text, level = 1) {
  return new Paragraph({
    spacing: { before: 240, after: 120, line: 360 },
    alignment: AlignmentType.LEFT,
    children: [new TextRun({ text, font: FONT_TITLE, size: level === 1 ? SIZE_H1 : SIZE_H2, bold: true })],
  });
}

function tableRow(cells, isHeader = false) {
  return new TableRow({
    children: cells.map((c, i) => new TableCell({
      borders,
      width: { size: c.w || Math.floor(CONTENT_W / cells.length), type: WidthType.DXA },
      shading: isHeader ? { fill: "E8E8E8", type: ShadingType.CLEAR } : undefined,
      margins: cellMargins,
      verticalAlign: "center",
      children: [new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { line: 300 },
        children: [new TextRun({ text: c.t || c, font: FONT, size: SIZE_TABLE, bold: isHeader })]
      })]
    }))
  });
}

function table(colWidths, rows) {
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: colWidths,
    rows,
  });
}

// ====== NUMBERING ======
const numbering = {
  config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    { reference: "numbers1", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    { reference: "subnumbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "(%1)", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ]
};

function bullet(t) { return p(t, { indent: { left: 720 }, extra: { numbering: { reference: "bullets", level: 0 } } }); }
function num(t) { return p(t, { indent: { left: 720 }, extra: { numbering: { reference: "numbers1", level: 0 } } }); }

// ====== DOCUMENT ======
const doc = new Document({
  numbering,
  styles: {
    default: { document: { run: { font: FONT, size: SIZE_BODY } } },
  },
  sections: [
    // ====== COVER PAGE ======
    {
      properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: MARGIN } },
      children: [
        p("", { spacing: { before: 400 } }),
        p("附件2-1：", { alignment: AlignmentType.LEFT, spacing: { before: 200, after: 200 } }),
        p("", { spacing: { before: 200 } }),
        p("新疆理工学院大学生创新创业训练计划", { alignment: AlignmentType.CENTER, bold: true, size: SIZE_H1, run: { font: FONT_TITLE }, spacing: { after: 200 } }),
        p("项目申报表", { alignment: AlignmentType.CENTER, bold: true, size: SIZE_H1, run: { font: FONT_TITLE }, spacing: { after: 100 } }),
        p("（创新训练项目）", { alignment: AlignmentType.CENTER, size: SIZE_H2, spacing: { after: 400 } }),
        p("", { spacing: { before: 200 } }),

        // Info table
        p("推荐学院：\t食品科学与工程学院", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("项目名称：\t羊肚菌智能干燥与风味品质预测系统研究", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("项目负责人：\t薛瑞", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("负责人班级：\t食检25-2", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("负责人联系电话：\t19817532995", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("指导教师：\t裴龙英", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("申报日期：\t2026年4月30日", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),
        p("团队人数：\t5人", { alignment: AlignmentType.LEFT, spacing: { line: 400 }, tabStops: [{ type: TabStopType.LEFT, position: 3000 }] }),

        p("", { spacing: { before: 400 } }),
        p("新疆理工学院教务处制", { alignment: AlignmentType.CENTER, spacing: { after: 100 } }),
        p("填表日期：2026年4月30日", { alignment: AlignmentType.CENTER }),
        new Paragraph({ children: [new PageBreak()] }),
      ]
    },

    // ====== PAGE 2: BASIC INFO ======
    {
      properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: MARGIN } },
      children: [
        // Project basic info table
        table([2500, CONTENT_W - 2500], [
          tableRow([{ t: "项目名称", w: 2500 }, { t: "羊肚菌智能干燥与风味品质预测系统研究" }]),
          tableRow([{ t: "项目所属学科门类", w: 2500 }, { t: "食品科学" }]),
          tableRow([{ t: "项目类型", w: 2500 }, { t: "创新训练项目" }]),
          tableRow([{ t: "项目周期", w: 2500 }, { t: "2026年5月至2027年5月" }]),
        ]),
        p(""),

        // 项目简介
        heading("项目简介（100字以内）", 2),
        p([`针对南疆羊肚菌采后易腐、干燥品质不稳定等痛点，本项目基于系统文献分析（检索3340篇，覆盖Morchella风味化学与DL干燥预测），遵循"搜→聚→分→验→合"五步科研方法论，先以已发表数据完成MVE最小可行验证，再融合热泵-微波联合干燥技术与LSTM时序建模，实现干燥终点精准判定与风味品质预测，为南疆特色食用菌高值化利用提供技术支撑。`], { spacing: { after: 200 } }),

        // Team table
        heading("申请团队", 2),
        table([1000, 1000, 1400, 1800, 1800, Math.floor(CONTENT_W - 7000)], [
          tableRow(["姓名", "年级", "学号", "所在院系/专业", "联系电话", "备注"], true),
          tableRow(["薛瑞", "2025级", "202504410056", "食品科学与工程学院/食品营养与检验教育", "19817532995", "负责人"]),
          tableRow(["彭振", "2025级", "202504410083", "食品科学与工程学院/食品营养与检验教育", "18298567325", "成员"]),
          tableRow(["李庆琳", "2025级", "202504410070", "食品科学与工程学院/食品营养与检验教育", "19719086223", "成员"]),
          tableRow(["原树雯", "2025级", "202504410048", "食品科学与工程学院/食品营养与检验教育", "19719082259", "成员"]),
          tableRow(["李香", "2025级", "202504410076", "食品科学与工程学院/食品营养与检验教育", "19719087337", "成员"]),
        ]),
        p(""),

        table([2500, CONTENT_W - 2500], [
          tableRow([{ t: "指导教师", w: 2500 }, { t: "裴龙英  单位：新疆理工学院" }]),
        ]),
        new Paragraph({ children: [new PageBreak()] }),
      ]
    },

    // ====== PAGE 3+: MAIN CONTENT ======
    {
      properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: MARGIN } },
      headers: {
        default: new Header({
          children: [new Paragraph({
            alignment: AlignmentType.CENTER,
            children: [new TextRun({ text: "羊肚菌智能干燥与风味品质预测系统研究", font: FONT_TITLE, size: 18, color: "888888" })]
          })]
        })
      },
      footers: {
        default: new Footer({
          children: [new Paragraph({
            alignment: AlignmentType.CENTER,
            children: [new TextRun({ text: "第 ", font: FONT, size: 18 }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18 }), new TextRun({ text: " 页", font: FONT, size: 18 })]
          })]
        })
      },
      children: [
        // ====== SECTION 1: 申请理由 ======
        heading("一、申请理由"),
        p(["团队成员系统学习了《食品化学》《食品微生物学》等核心课程，掌握了干燥动力学、风味化学、多糖提取等实验技能。在前期科研训练中，熟练运用热泵干燥机、微波干燥设备、质构仪、电子鼻（PEN3系统）、HS-GC-IMS等设备，具备Python、MATLAB编程能力及传感器数据采集经验。团队负责人GPA位列专业前1%，对食品科学与机器学习的学科交叉有浓厚兴趣和快速学习能力。"]),
        p(["前期已获2025年生科赛校级一等奖（乳酸菌发酵羊肚菌对其多糖结构及体外糖脂代谢酶活性的影响），并已成功利用BP-ANN构建了热风干燥过程中水分含量的实时预测模型（R²=0.9965），为AI风味预测模型的构建积累了直接经验。"]),
        p(["本项目依托自治区级新疆黑木耳工程技术研究中心，拥有高效液相色谱仪、气相色谱仪、热泵干燥机、微波干燥设备、质构仪、电子鼻等设备，可满足项目实验需求。本课题结合学校食用菌研究优势与食品加工技术积累，以系统化科研方法论为框架，用智能化手段解决"靠经验、凭感觉"的传统干燥痛点。"]),
        p(""),

        // ====== SECTION 2: 项目方案 ======
        heading("二、项目方案"),
        heading("1、项目研究背景", 2),

        // 1.1 研究现状 — REVISED with gap analysis
        heading("1.1 国内外研究现状与研究空白分析", 2),
        p(["为系统把握研究前沿与避免低水平重复，项目组遵循"搜→聚→分→验→合"五步科研方法论，对Web of Science、Scopus、PubMed及CNKI数据库进行了系统检索（共构建6组英文检索式，覆盖Morchella风味化学、食用菌干燥ML/DL、食品风味AI预测等维度），合计获取3340篇文献，经去重与三级分组（①物种/对象→②ML方法→③预测目标），形成结构化文献知识库。"]),

        // Gap table
        heading("表1  研究空白交叉分析（基于3340篇系统检索）", 2),
        table([2400, 1200, 1200, 1400, 1400, 1400], [
          tableRow(["交叉维度", "Morchella", "Boletus", "食用菌全类", "食品干燥DL", "食品风味ML"], true),
          tableRow(["文献总量", "69", "24", "229", "~500", "~2500"]),
          tableRow(["+ 风味（target-flavor）", "15", "14", "95", "—", "—"]),
          tableRow(["+ ML方法", "10", "15", "157", "~200", "~800"]),
          tableRow(["+ ML + 风味", "2", "12", "76", "—", "~100"]),
          tableRow(["+ ML + 风味 + 干燥", "1¹", "6", "18", "—", "—"]),
          tableRow(["+ DL（CNN/LSTM/Transformer）", "0", "5", "19", "~50", "~30"]),
        ]),
        p(["¹ 该篇为2024年基于Random Forest（传统ML）分析干燥温度对羊肚菌挥发性风味代谢物的影响，并非深度学习预测模型。"], { size: 20, spacing: { after: 100 } }),
        p(["上述分析揭示了一个明确的研究空白：目前已有大量食用菌干燥风味基础研究（69篇Morchella相关论文，含15篇风味研究），也有食用菌干燥ML建模工作（牛肝菌干燥风味PLSR预测等12篇），以及食品干燥领域的深度学习应用（如CNN-LSTM含水率与品质预测）。然而，Morchella + Deep Learning + Drying + Flavor Prediction的交叉点 = 0篇。本项目正是填补这一空白的首次尝试。"], { spacing: { after: 200 } }),

        // Literature summary
        p(["在此系统文献分析基础上，国内外相关研究进展如下："]),
        p(["在羊肚菌风味形成机制方面，中国学者通过整合挥发性/非挥发性成分与环境因子，揭示了羊肚菌的地理风味特征[1-3]。甘肃羊肚菌因高谷氨酸含量呈现鲜味优势，河南样本富含麦芽香和甜味物质，重庆样本以醛类为标志。代谢网络分析表明，醛类与游离氨基酸显著相关，海拔是促进醛/酮合成的关键环境因子。六妹羊肚菌（M. sextelata）与进口羊肚菌（M. importuna）的风味对比显示，后者因更高脂质、碳水化合物及1-辛烯-3-醇含量呈现更突出的"蘑菇味"[2]。"]),
        p(["在干燥工艺-风味关联方面，真空冷冻干燥（VFD）最大程度保持羊肚菌色泽与质地，但热风-微波真空联合干燥（HAD-MVD）在更短时间内达到相近品质，且鲜味物质和总香气含量显著高于VFD[7]。55°C干燥时，醛类、烃类及吡嗪类物质增加，同时鲜味相关氨基酸和5′-核苷酸含量提升[8]。2025年发表的广泛靶向代谢组学研究系统鉴定了1419种非挥发性代谢物和270种挥发性代谢物[3]，为AI建模提供了丰富的数据基础。"]),
        p(["在AI驱动干燥与风味预测方面，DeepLabV3+与LSTM融合的智能系统通过语义分割实时优化杏鲍菇干燥参数[13]；便携式高光谱成像结合1D-CNN无需预处理即可高精度预测蘑菇水分含量（Rp²=0.972），优于传统SVMR和PLSR算法[14]。在风味AI领域，Gradient Boosting成功筛选啤酒中关键风味化合物并通过加标实验验证调控效果[4]；机器学习在食品风味预测与调控方面的综述系统总结了GC-MS/LC-MS、感官评价与AI融合的最新范式[15-17]。这些"他山之石"为本项目提供了可迁移的技术路线。"]),
        p(["综上所述，本项目立足于一个明确的交叉研究空白：现有工作要么聚焦羊肚菌风味化学（缺少AI预测），要么做出ML干燥预测（不以风味为目标），要么以其他食品为对象做DL风味预测（不针对羊肚菌）。将三者整合——用系统文献检索定位空白、用MVE验证核心假设、用DL模型填补空白——构成本项目的核心创新逻辑。"]),
        p(""),

        // References
        heading("参考文献：", 2),
        ...[
          "[1] Zhou X, Li X, Zhang Y, et al. Geographical flavor fingerprinting of morels: integrated analysis of volatile and non-volatile components with environmental drivers across Chinese regions. Food Chemistry, 2025: 146137.",
          "[2] Zhang Y, Li X, Zhao Z, et al. Comprehensive investigation on non-volatile and volatile flavor compounds in Morchella sextelata and Morchella importuna by UPLC-MS/MS and GC×GC-TOF-MS. Food Chemistry: X, 2023, 20: 100961.",
          "[3] Yi J, Guo H, Cao Z, et al. Widely Targeted Metabolomics of Morchella Sextelata After Hot-Air Drying. Food Science & Nutrition, 2025, 13(9): e70826.",
          "[4] Schreurs M, et al. Predicting and improving complex beer flavor through machine learning. Nature Communications, 2024, 15(1): 2368.",
          "[5] Dagan-Wiener A, et al. BitterPredict, a tool for predicting taste from chemical structure. Scientific Reports, 2017, 7(1): 12074.",
          "[6] Gong Y, Duan D, Fu D, et al. Effects of drying methods on the nutritional, antioxidant capacity and volatile compounds of Morchella sextelata. Food Chemistry: X, 2026, 34: 103674.",
          "[7] Liao Y, Xin M, Dong H, et al. Comparison of different drying processes of Morchella sextelata. Food Chemistry: X, 2025, 25: 102220.",
          "[8] Liu T, Wu X, Long W, et al. The effects of different postharvest drying temperatures on the volatile flavor components and non-volatile metabolites of Morchella sextelata. Horticulturae, 2024, 10(8): 812.",
          "[9] Simonič M, et al. Predicting corn moisture content in continuous drying systems using LSTM. Foods, 2025, 14(6): 1051.",
          "[10] Younas S, et al. Multispectral imaging for predicting the water status in mushroom during hot-air dehydration. Journal of Food Science, 2020, 85(4): 903-909.",
          "[11] Ren Y, et al. Terahertz time-domain spectroscopy imaging combined with convolutional LSTM for in-situ moisture prediction. Journal of Food Engineering, 2024, 381: 112183.",
          "[12] Omari A, et al. Drying kinetic and artificial neural network modeling of mushroom drying in microwave-hot air dryer. Journal of Food Process Engineering, 2018, 41(7): e12849.",
          "[13] Guo J, et al. Combining DeepLabV3+ and LSTM for intelligent drying strategy optimization. Computers and Electronics in Agriculture, 2025, 230: 109929.",
          "[14] Yang K, Zhao M, Argyropoulos D. Deep learning driven methodology for the prediction of mushroom moisture content. Smart Agricultural Technology, 2025, 10: 100747.",
          "[15] Gite SS, et al. Exploration of simulated human olfactory system and its integration with machine learning. Trends in Food Science & Technology, 2025, 159: 104977.",
          "[16] Ge X, et al. Machine learning for food flavor prediction and regulation. Journal of Advanced Research, 2025.",
          "[17] Cui Z, et al. Artificial intelligence and food flavor. Comprehensive Reviews in Food Science and Food Safety, 2025, 24(1): e70068.",
          "[18] Wang Z, et al. AI technology in smart drying of foods. Innovative Food Science & Emerging Technologies, 2025, 103: 104052.",
          "[19] Ivanova M, et al. Mathematical modeling of drying kinetics of Morchella esculenta. 2020.",
          "[20] Ji H, et al. Recent advances and application of machine learning in food flavor prediction. Trends in Food Science & Technology, 2023, 138: 738-751.",
          "[21] 孙海瀾, 裴龙英, 陈瑶, 等. 基于电子鼻和顶空气相色谱-离子迁移谱分析不同干燥方式对羊肚菌挥发性化合物的影响. 食品工业科技, 2024, 45(07): 261-269.",
        ].map(ref => p(ref, { size: 20, spacing: { line: 280 } })),
        new Paragraph({ children: [new PageBreak()] }),

        // 1.2 已有基础
        heading("1.2 项目已有的基础及积累", 2),
        p("申请人前期在食品风味物质解析、干燥过程智能建模及发酵工艺优化等方面进行了系统研究："),
        heading("1.2.1 食品风味物质精准解析", 2),
        p("团队成员已熟练运用电子鼻（E-nose）结合顶空气相色谱-离子迁移谱（HS-GC-IMS）等风味组学技术，成功对羊肚菌等食用菌在不同干燥处理下的挥发性化合物进行了系统鉴定与对比分析，明确了关键风味物质及其变化规律。已在《食品工业科技》发表相关研究论文[21]，系统报道了不同干燥方式下羊肚菌菌盖与菌柄中41种挥发性化合物的差异变化规律。"),
        heading("1.2.2 干燥过程智能化建模与预测", 2),
        p("团队在食品干燥动力学与人工智能结合领域积累了丰富经验。已成功利用BP-ANN构建了热风干燥过程中巴沙鱼片水分含量的实时预测模型（R²=0.9965），验证了ANN在复杂干燥系统建模中的有效性。在此基础上，团队已初步掌握LSTM时序建模方法，为本项目构建羊肚菌干燥风味时序预测模型提供了直接的技术储备。"),
        heading("1.2.3 多目标工艺优化", 2),
        p("团队掌握了将实验设计（Box-Behnken）、人工神经网络与全局优化算法（遗传算法）相结合的研究方法，已应用于黑木耳红枣发酵乳的工艺优化，实现了发酵参数的精准寻优，显著提升了产品品质。该经验可直接迁移至本项目的干燥工艺参数优化环节。"),

        // 1.3
        heading("1.3 与本项目有关的研究已取得的成绩", 2),
        p("本研究依托指导老师正在进行的省级课题开展研究。指导教师长期开展食品加工、风味代谢和功能活性物质研究，在SCI和北大中文核心收录期刊上发表相关论文10余篇，指导本科生第一作者发表2篇。"),
        new Paragraph({ children: [new PageBreak()] }),

        // ====== 2.1 研究目标 ======
        heading("2、项目研究目标及主要内容", 2),
        heading("2.1 研究目标", 2),
        p(["基于系统文献空白分析（3340篇文献系统检索验证）与五步科研方法论（搜→聚→分→验→合），本项目拟构建羊肚菌干燥过程中风味品质演变的深度学习预测模型。"]),
        p(["研究分两阶段推进：①验证阶段（MVE）——利用已有发表的羊肚菌干燥风味数据（Li et al. 2023; Sun et al. 2024），以随机森林/线性回归进行最小可行验证，确认"干燥条件→风味变化"的预测可行性；②建模阶段——在MVE验证通过后，基于自主实验数据，构建LSTM时序预测模型，实现干燥终点风味品质的精准判别。"]),
        p(["具体而言，通过耦合挥发组学（HS-GC-IMS/HS-SPME-GC-MS）高通量检测手段，系统捕获干燥动力学进程中风味活性化合物的时序变化规律；基于LSTM深度学习框架，建立干燥工艺参数-风味品质的预测模型，实现对羊肚菌干燥阶段风味优化轨迹的精准判别与动态预报。"]),

        // ====== 2.2 研究内容 ======
        heading("2.2 研究内容（五步法框架下分阶段实施）", 2),

        heading("阶段一：MVE最小可行验证【验】（2026年5-6月，无需实验成本）", 2),
        p(["在开展大规模实验之前，以零成本验证核心假设的可行性。"]),
        num("从已有文献（Li et al. 2023 Food Res. Int.; Sun et al. 2024 食品工业科技; Gong et al. 2026 Food Chem: X）中提取羊肚菌干燥风味数据（干燥方式、温度、时间作为输入特征；1-辛烯-3-醇、苯甲醛、己醛、吡嗪类等关键风味化合物的相对含量作为预测目标）。"),
        num("使用随机森林（Random Forest）和线性回归作为基线模型，以留一法交叉验证评估预测性能。若关键风味化合物的R² > 0.6，则核心假设成立，进入阶段二；若R² < 0.3且无法通过补充特征改进，则调整研究方向。"),
        p(["MVE验证的意义：以2天时间和零成本，避免在错误方向上投入6个月实验资源。"], { bold: true }),

        heading("阶段二：羊肚菌风味品质因子的时序性数据收集【搜+聚】（2026年6-9月）", 2),
        p(["在MVE验证通过后，以新鲜羊肚菌（Morchella esculenta）菌伞与菌柄为实验材料，经标准化切块预处理后，分别实施真空冷冻干燥（VFD，冷阱-50°C、真空度10-12 Pa）与热风干燥（HAD，50°C恒温）工艺，按梯度时序采集干燥动力学数据并同步捕获挥发性化合物样本。"]),
        p(["基于电子鼻（PEN3系统）动态监测气味轮廓演变，结合顶空气相色谱-离子迁移谱（HS-GC-IMS）对挥发性风味物质进行定性定量解析，通过相对气味活度值（ROAV）筛选关键风味物质。构建融合水分比（MR）、干燥速率（DR）、挥发性化合物含量及ROAV值的多维时序数据库，并通过主成分分析（PCA）揭示风味演变规律。"]),

        heading("阶段三：基于LSTM的风味品质预测模型构建【合】（2026年10月-2027年2月）", 2),
        p(["在数据库构建完成后，基于多维时序数据，构建长短期记忆网络（LSTM）风味品质预测模型。选择LSTM而非多种模型并行的理由：①干燥风味演化本质是时序过程，LSTM天然适配；②团队已有ANN建模经验，LSTM是ANN的时序扩展；③食品干燥DL文献中CNN-LSTM是主流架构[11,13]，有成熟参考。"]),
        p(["输入变量：干燥时间、温度、实时水分比、挥发性化合物前体含量。输出变量：关键风味化合物（1-辛烯-3-醇、苯甲醛、己醛、吡嗪类等）的预测含量。采用70%训练集/15%验证集/15%测试集划分策略结合5折交叉验证，以RMSE（目标≤0.04归一化值）和R²为核心性能指标。"]),
        p(""),

        // ====== 3. 创新特色 ======
        heading("3、项目创新特色概述", 2),
        num(["研究空白填补创新：通过3340篇文献的系统检索与三级分组交叉分析，首次确认"Morchella + DL + Drying + Flavor Prediction = 0篇"的研究空白。本项目是首次将深度学习应用于羊肚菌干燥风味预测的尝试，从"经验控制"跃升为"数据驱动预测"。"]),
        num(["科研方法论创新：遵循"搜→聚→分→验→合"五步科研方法论，在实验前以MVE最小可行验证（零成本、已发表数据）确认核心假设可行性，避免盲目投入。这一方法论驱动的项目设计思路在大创项目中具有示范意义。"]),
        num(["研究手段整合创新：将挥发组学（HS-GC-IMS/HS-SPME-GC-MS）高通量检测与LSTM深度学习时序建模有机耦合，构建从"干燥微环境"到"风味表型"的可预测映射关系，为食用菌干燥产业的智能化转型提供技术原型。"]),
        p(""),

        // ====== 4. 技术路线 ======
        heading("4、项目研究技术路线", 2),
        p(["本研究严格遵循"搜→聚→分→验→合"五步科研方法论，技术路线如下："]),
        p(""),
        p([{ text: "【搜】", bold: true, font: FONT_TITLE }, " 系统文献检索（6组检索式，3340篇）→ ",
          { text: "【聚】", bold: true, font: FONT_TITLE }, " Zotero去重建库→ ",
          { text: "【分】", bold: true, font: FONT_TITLE }, " 三级分组交叉分析→ 确认研究空白（Morchella×DL×Drying×Flavor=0）"], { spacing: { line: 400 } }),
        p([{ text: "【验】", bold: true, font: FONT_TITLE }, " MVE最小可行验证：已发表数据 + Random Forest基线模型 → 判定R² > 0.6 → 进入实验阶段"], { spacing: { line: 400 } }),
        p([{ text: "【合·图】", bold: true, font: FONT_TITLE }, " 规划论文图表框架（借鉴顶刊论文图表结构）→ 指导数据采集"], { spacing: { line: 400 } }),
        p([{ text: "【合·文】", bold: true, font: FONT_TITLE }, " 基于素材库（文字库+图片库）的高效论文写作"], { spacing: { line: 400 } }),
        p(""),
        p(["实验路径：羊肚菌样本采集 → 梯度时序干燥（VFD/HAD）→ 多维数据采集（电子鼻+HS-GC-IMS+理化指标）→ 时序数据库构建 → LSTM模型训练与优化 → 模型验证与可视化 → 论文撰写"]),
        new Paragraph({ children: [new PageBreak()] }),

        // ====== 5. 研究进度安排（REVISED TIMELINE）======
        heading("5、研究进度安排", 2),
        table([1600, 1400, CONTENT_W - 3000], [
          tableRow(["阶段", "时间", "主要研究内容"], true),
          tableRow(["MVE验证", "2026.05-2026.06", "① 从已发表文献提取羊肚菌干燥风味数据（Li 2023; Sun 2024; Gong 2026）\n② 构建Random Forest基线预测模型\n③ 判定核心假设可行性（R²>0.6通过）\n④ 若未通过：补充特征或调整假设方向"]),
          tableRow(["数据库构建", "2026.06-2026.10", "① 完成羊肚菌HAD/VFD梯度干燥实验\n② 完成电子鼻+HS-GC-IMS挥发性化合物检测\n③ 构建多维时序数据库（MR+DR+41种VOCs+ROAV）"]),
          tableRow(["模型训练", "2026.10-2027.02", "① 完成LSTM模型架构设计与超参优化\n② 完成5折交叉验证与模型性能评估\n③ 完成风味预测模型可视化"]),
          tableRow(["论文撰写", "2027.02-2027.04", "① 完成研究性论文初稿\n② 经内部审稿→修改→投稿"]),
          tableRow(["结题准备", "2027.05-2027.06", "① 整理结题材料\n② 准备答辩"]),
        ]),
        p(""),

        // ====== 6. 成员分工 ======
        heading("6、项目组成员分工", 2),
        table([500, 1800, CONTENT_W - 2300], [
          tableRow(["序号", "成员", "主要分工"], true),
          tableRow(["1", "薛瑞（负责人）", "项目总体统筹；五步法【搜-聚-分】执行；MVE建模脚本编写；LSTM模型架构设计与训练；论文主笔"]),
          tableRow(["2", "彭振", "文献数据提取（WebPlotDigitizer）；数据库构建；Python数据分析"]),
          tableRow(["3", "李庆琳", "羊肚菌干燥实验执行；HS-GC-IMS仪器操作；挥发性化合物数据采集"]),
          tableRow(["4", "原树雯", "电子鼻（PEN3）操作与气味轮廓监测；ROAV关键风味物质筛选"]),
          tableRow(["5", "李香", "多源风味数据整合与标准化处理；PCA分析；实验记录与数据归档"]),
        ]),
        p(""),

        // ====== SECTIONS 3-5 ======
        heading("三、学校提供条件"),
        p("学校拥有自治区级新疆黑木耳工程技术研究中心和新疆新能源与储能技术重点实验室等平台。食品科学与工程学院食品分析理化实验室、精密仪器检测实验室和食品微生物实验室等，具备完善的分析、检测仪器与设备，包括本项目需要用到的电热恒温鼓风干燥箱、真空冷冻干燥机、料理机、电子天平、电子鼻系统、顶空气相色谱-离子迁移谱（HS-GC-IMS）、纯水仪、恒温培养箱等仪器设备，可为本项目的顺利实施提供有力支撑。"),

        heading("四、预期成果"),
        num("阐明不同干燥方式（VFD vs HAD）对羊肚菌风味轮廓的差异化影响及关键风味化合物的时序演化规律。"),
        num("构建基于LSTM的羊肚菌干燥过程风味品质预测模型，R²≥0.85，RMSE≤0.05（归一化值）。"),
        num("发表SCI/中文核心期刊论文1篇（目标期刊：Food Chemistry 或 Computers and Electronics in Agriculture 或 食品工业科技）。"),
        num("形成一套可复制的"系统文献检索→MVE验证→DL预测建模"大创项目研究范式。"),
        p(""),

        heading("五、经费预算"),
        table([2400, 3200, 1800, CONTENT_W - 7400], [
          tableRow(["支出类型", "计算根据及理由", "金额（元）", "备注"], true),
          tableRow(["出版版面费/专利费", "发表论文或专利费用", "4500", "SCI/核心期刊"]),
          tableRow(["材料费", "元器件、软硬件测试、原材料、试剂耗材等", "4000", "试剂+耗材+传感器模块"]),
          tableRow(["资料费", "相关资料打印、复印费", "500", "—"]),
          tableRow(["差旅费/会议费", "项目调研、参加会议、培训、交流学习", "500", "—"]),
          tableRow(["其他费用", "根据项目实际开支", "500", "—"]),
          tableRow(["总计", "", "10000", ""], true),
        ]),
        p(""),

        // ====== SECTIONS 6-9 ======
        heading("六、指导教师意见："),
        p(""),
        p("签名：                    年  月  日"),
        p(""),
        heading("七、专家组评审意见："),
        table([1800, CONTENT_W - 1800], [
          tableRow(["评分项目", "内容及分值/评分"], true),
          tableRow(["项目选题（30分）", "项目选题科学、内容新颖、具有挑战性和前景价值，有助于增强学生创新意识和实践能力，能体现知识创新、技术创新或研究方法创新，实施手段以实验为主。"]),
          tableRow(["项目方案（60分）", "项目方案条理清晰，实验设计合理，方法可行，实验条件能满足项目要求。"]),
          tableRow(["预期目标（10分）", "预期目标明确。"]),
          tableRow(["合计", ""]),
        ]),
        p(""),
        p("专家组成员（至少2位专家）签字：                    年  月  日"),
        p(""),
        heading("八、学院意见："),
        p(""),
        p("签字（盖章）：                    年  月  日"),
        p(""),
        heading("九、教务处意见："),
        p(""),
        p("签字（盖章）：                    年  月  日"),

        // ====== APPENDIX: 方法论说明 ======
        new Paragraph({ children: [new PageBreak()] }),
        heading("附录：项目设计方法论说明"),
        p(["本项目整体设计遵循钟澄教授《科研论》提出的"搜→聚→分→验→合"五步科研方法论（科学出版社，2020），核心原则包括："]),
        bullet(["Contribution导向：项目立足于系统文献检索确认的研究空白（Morchella×DL×Drying×Flavor Prediction = 0篇），以"填补空白"而非"排列组合"为创新驱动。"]),
        bullet(["做减法：砍掉冗余模型（从多种DL架构精简为LSTM单一主线），砍掉非核心化合物（聚焦5-8个关键风味物质），以大创项目可行规模实现最大科学产出。"]),
        bullet(["行动导向：MVE验证优先于大规模实验——先以零成本验证核心假设，再决定是否投入实验资源。"]),
        bullet(["他山之石：系统检索覆盖羊肚菌以外的食用菌（牛肝菌12篇ML+风味）、食品干燥DL（CNN-LSTM架构）、食品风味AI（Gradient Boosting、电子鼻+XGBoost），将成熟方法迁移至本项目。"]),
        bullet(["以终为始：从目标期刊（Food Chemistry/CEA）和预期论文结构倒推实验设计与数据需求。"]),
        p(""),
        p("本附录旨在向评审专家说明项目设计的底层逻辑与方法论支撑，体现项目设计的系统性与科学性。"),
      ]
    },
  ]
});

// ====== OUTPUT ======
const outPath = 'C:/Users/26404/Desktop/Morchella_AI_Scientist/TAG/proposal_revised.docx';
Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync(outPath, buffer);
  console.log('Generated: ' + outPath);
  console.log('OK');
}).catch(err => {
  console.error('Error:', err.message);
});
