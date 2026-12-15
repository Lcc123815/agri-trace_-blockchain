# -*- coding: utf-8 -*-
"""
生成《农产品溯源管理系统 数据库课程设计报告》Word 文档。

运行：python 生成报告.py     （需先运行 生成图表.py 生成插图）
依赖：python-docx、matplotlib（仅绘图脚本需要）
"""

import os
from datetime import date

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "图")
OUT = os.path.join(BASE, "农产品溯源管理系统数据库课程设计报告.docx")

HEI = "黑体"
SONG = "宋体"
KAI = "楷体"
MONO = "Consolas"


# ----------------------------------------------------------------------------- 
# 基础工具
# -----------------------------------------------------------------------------
def set_font(run, name=SONG, size=12, bold=False, color=None, underline=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.underline = underline
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:ascii"), name if name != SONG else "Times New Roman")
    rfonts.set(qn("w:hAnsi"), name if name != SONG else "Times New Roman")


def shade(element, fill):
    pPr = element.get_or_add_pPr() if hasattr(element, "get_or_add_pPr") else element
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def body(doc, text, indent=True, size=12, space_after=6, align=None, bold=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = Pt(size * 2) if indent else Pt(0)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    set_font(run, SONG, size, bold=bold)
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 1"]
    pf = p.paragraph_format
    pf.space_before = Pt(18)
    pf.space_after = Pt(10)
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_font(run, HEI, 16, bold=True, color="1F3864")
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 2"]
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_font(run, HEI, 13.5, bold=True, color="1F3864")
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 3"]
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(4)
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_font(run, HEI, 12, bold=True, color="000000")
    return p


def caption(doc, text, before=2, after=10):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, SONG, 10.5)
    return p


def figure(doc, filename, cap, width=14.4):
    path = os.path.join(FIG, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width))
    caption(doc, cap)


def shot(doc, filename, cap, width=15.0, hint=None):
    """运行截图：图片存在则插入，不存在则留带边框的空位提示，便于后续补图后重跑。"""
    path = os.path.join(FIG, filename)
    if os.path.exists(path):
        figure(doc, filename, cap, width=width)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(hint or f"[待插入截图 {filename}]")
    set_font(r, KAI, 10.5, color="808080")
    caption(doc, cap)


def _cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table(doc, headers, rows, cap=None, widths=None, font_size=9.5, first_col_bold=False,
          align="center"):
    if cap:
        caption(doc, cap, before=8, after=4)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(text)
        set_font(run, HEI, font_size, bold=True)
        _cell_shade(cell, "DCE6F1")
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cell = cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(text))
            set_font(run, SONG, font_size, bold=(first_col_bold and i == 0))
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    # 表头与首行数据绑定，避免表被拆成“标题 + 表头 + 1 行”的孤儿
    for row in list(t.rows)[:2]:
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.keep_with_next = True
    # 禁止单行跨页断裂
    for row in t.rows:
        trPr2 = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr2.append(cant)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def _dw(ch):
    """显示宽度：中文按 2，ASCII 按 1"""
    return 2 if ord(ch) > 0x2E80 else 1


def _wrap_line(line, budget):
    """按显示宽度折行，尽量在空格处断开，续行缩进 4 格"""
    out = []
    while sum(_dw(c) for c in line) > budget:
        acc, cut, i = 0, None, 0
        for i, ch in enumerate(line):
            acc += _dw(ch)
            if acc > budget:
                break
            if ch == " ":
                cut = i
        if not cut or cut < 12:
            cut = max(i, 1)
        out.append(line[:cut].rstrip())
        line = "    " + line[cut:].lstrip()
    out.append(line)
    return out


def code(doc, text, size=7.8, fill="F5F5F5"):
    budget = int(410 / (0.55 * size))
    for raw in text.rstrip("\n").split("\n"):
        for line in _wrap_line(raw, budget):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.0
            pf.left_indent = Cm(0.4)
            pf.right_indent = Cm(0.1)
            shade(p._p, fill)
            run = p.add_run(line if line.strip() else " ")
            set_font(run, MONO, size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def schema(doc, name, attrs, note=None):
    """关系模式：主键属性加下划线"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(4)
    pf.space_after = Pt(2)
    pf.left_indent = Pt(12)
    run = p.add_run(name + "（")
    set_font(run, SONG, 11.5, bold=True)
    for i, (text, is_pk) in enumerate(attrs):
        r = p.add_run(text)
        set_font(r, SONG, 11.5, underline=is_pk, bold=is_pk)
        if i < len(attrs) - 1:
            r2 = p.add_run("，")
            set_font(r2, SONG, 11.5)
    r = p.add_run("）")
    set_font(r, SONG, 11.5, bold=True)
    if note:
        p2 = doc.add_paragraph()
        pf2 = p2.paragraph_format
        pf2.line_spacing = 1.3
        pf2.space_before = Pt(0)
        pf2.space_after = Pt(6)
        pf2.left_indent = Pt(24)
        r = p2.add_run(note)
        set_font(r, KAI, 10.5, color="404040")


def add_toc(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "在此处右键选择“更新域”生成目录"
    fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")
    for el in (fld1, instr, fld2, t, fld3):
        run._r.append(el)


def page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    for el in (fld1, instr, fld2):
        run._r.append(el)
    set_font(run, SONG, 9)


# -----------------------------------------------------------------------------
# 文档初始化
# -----------------------------------------------------------------------------
doc = Document()

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(2.8)

style = doc.styles["Normal"]
style.font.name = SONG
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

# 目录采用 TOC 域，打开文档后右键“更新域”即可生成（脚本末尾会用 Word 预先生成一次）

# -----------------------------------------------------------------------------
# 封面
# -----------------------------------------------------------------------------
for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("数据库原理与应用")
set_font(r, HEI, 18, bold=True, color="1F3864")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(20)
r = p.add_run("课 程 设 计 报 告")
set_font(r, HEI, 34, bold=True, color="1F3864")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(34)
r = p.add_run("农产品溯源管理系统")
set_font(r, HEI, 24, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
r = p.add_run("——数据库设计与实现")
set_font(r, HEI, 16)

for _ in range(3):
    doc.add_paragraph()

info = [
    ("学　　院", "软件学院"),
    ("专　　业", "软件工程"),
    ("班　　级", "软件工程 2421 班"),
    ("姓　　名", "李晨晨"),
    ("学　　号", "2421241004"),
    ("指导教师", "张田田　王晗"),
]
t = doc.add_table(rows=0, cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in info:
    cells = t.add_row().cells
    cells[0].width = Cm(3.6)
    cells[1].width = Cm(7.4)
    p0 = cells[0].paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r0 = p0.add_run(k + "：")
    set_font(r0, SONG, 13)
    p1 = cells[1].paragraphs[0]
    r1 = p1.add_run(v)
    set_font(r1, SONG, 13)

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("2026 年 12 月")
set_font(r, SONG, 14)

doc.add_page_break()

# -----------------------------------------------------------------------------
# 摘要
# -----------------------------------------------------------------------------
h1(doc, "摘　要")

body(doc, "农产品从田间到餐桌要经历种植、采收、加工、质检、销售等多个环节，任一环节的信息缺失都会导致"
          "“来源说不清、责任找不到”。本设计以农产品溯源业务为对象，按数据库设计的规范流程完成全套方案："
          "需求分析梳理溯源链条上的关键节点与业务规则并绘制数据流图；概念结构设计给出 9 个实体的局部 "
          "E-R 图与以“产品批次”为枢纽的全局 E-R 图；逻辑结构设计完成 E-R 到关系模式的转换、"
          "函数依赖分析与范式判定；物理设计完成建库建表、约束与索引、视图、触发器、存储过程与函数、"
          "事件调度以及账号权限设计；数据处理部分给出每表不少于 50 条的模拟数据、10 条典型查询、"
          "3 个视图化统计口径与事务控制示例。")

body(doc, "全部 SQL 脚本已在 MySQL 9.2 实例上从零执行验证：10 张表、5 个视图、3 个触发器、3 个存储过程、"
          "2 个函数、2 个事件、10 个索引全部创建成功；导入的数据规模为生产基地 56、农资物料 56、客户 56、"
          "产品批次 60、种植记录 366、加工记录 121、质检明细 120、销售记录 77、存证区块 167、系统用户 60，"
          "并通过“销售不合格批次被拒绝”“超量销售被拒绝”“建批事务回滚”等反例验证了数据库层面的"
          "业务规则拦截能力。")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
r = p.add_run("关键词：")
set_font(r, HEI, 12, bold=True)
r = p.add_run("农产品溯源；数据库设计；E-R 模型；第三范式；触发器；视图")
set_font(r, SONG, 12)

doc.add_page_break()

# -----------------------------------------------------------------------------
# 目录
# -----------------------------------------------------------------------------
h1(doc, "目　录")
add_toc(doc)

# 预先定义 TOC 1—3 样式，避免目录行沿用正文 1.5 倍行距而占满三页
from docx.enum.style import WD_STYLE_TYPE

for i in (1, 2, 3):
    try:
        st = doc.styles.add_style(f"TOC {i}", WD_STYLE_TYPE.PARAGRAPH)
    except Exception:
        st = doc.styles[f"TOC {i}"]
    st.base_style = doc.styles["Normal"]
    st.paragraph_format.line_spacing = 1.15
    st.paragraph_format.space_before = Pt(1)
    st.paragraph_format.space_after = Pt(1)
    st.font.size = Pt(11)
    st.font.name = SONG
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

doc.add_page_break()


# -----------------------------------------------------------------------------
# 项目分工
# -----------------------------------------------------------------------------
h1(doc, "项目分工与个人贡献")

body(doc, "本课程设计由 2 人小组完成，组长负责总体方案与数据库设计与实现，组员负责需求调研、"
          "模拟数据构造与文档校对，具体分工如下表。")

table(doc,
      ["组号", "角色", "姓名", "学号", "任务分工", "完成指标", "完成程度", "个人贡献"],
      [["1", "组长", "李晨晨", "2421241004",
       "需求分析与数据流图、概念与逻辑结构设计、建库建表与约束、视图/触发器/存储过程/事件、"
       "典型查询与事务验证、报告与汇报材料统稿", "全部数据库对象建成并跑通，10 条查询可复现", "100%", "60%"],
       ["1", "组员", "贾赛莎", "2421241003",
       "溯源链条节点调研与业务规则整理、模拟数据构造与核对、E-R 图与表格排版校对、"
       "PPT 素材整理", "每表不少于 50 条数据且业务逻辑自洽", "100%", "40%"]],
      cap="表 0-1　项目分工与个人贡献",
      widths=[1.1, 1.3, 1.7, 2.3, 6.2, 3.6, 1.3, 1.3], align="left", font_size=8.5)

doc.add_page_break()

# -----------------------------------------------------------------------------
# 一、项目背景与设计目标
# -----------------------------------------------------------------------------
h1(doc, "一、项目背景与设计目标")

h2(doc, "1.1 选题背景")
body(doc, "食品安全事件一旦发生，监管部门和消费者最关心三个问题：这批农产品产自哪里、用过什么农资、"
          "有没有经过检验。传统台账分散在农户、加工厂、经销商手中，纸质记录易丢失、易涂改，"
          "出现问题时无法在短时间内还原事实链条.")
body(doc, "农产品溯源系统的核心是“一批次一档案”：以一个批次号为主线，把生产基地、种植过程中的每一次"
          "农事操作、加工环节、质检报告、销售流向全部串起来，消费者扫码即可看到完整链条，"
          "监管部门可据此完成召回与责任认定。本课程设计即围绕这一业务场景完成数据库设计："
          "从需求分析、概念结构设计、逻辑结构设计到物理实现与数据处理，形成一套可独立运行的数据库方案。")
body(doc, "需要说明的是，本课程设计的考核对象是数据库本身——表结构、约束、索引、视图、可编程对象与查询，"
          "不涉及前端界面与后端接口实现；文中所讨论的“原有实现”仅用于说明为什么需要这样设计表，"
          "不作为交付内容。")

h2(doc, "1.2 设计目标")
body(doc, "针对“信息分散、规则靠人工把关”的现状，本次设计明确四个目标：")
body(doc, "① 把五个关键节点（基地与批次、种植、加工、质检、销售）实体化为独立关系表，全部达到第三范式；"
          "② 以“产品批次”为全链路枢纽，统一对外溯源键 batch_no，所有环节记录通过外键挂接；"
          "③ 将业务规则下沉到数据库（CHECK 约束、触发器、存储过程、事件），使脏数据写不进来、"
          "超期与不合格批次能被自动发现；"
          "④ 用视图封装消费者溯源查询与后台统计，把多表连接与业务口径固化在数据库侧。", indent=True)
body(doc, "设计成果为 10 张表、5 个视图、3 个触发器、3 个存储过程、2 个函数、2 个事件与 10 条典型查询，"
          "全部脚本在 MySQL 9.2 上从零执行验证，并导入每表不少于 50 条的模拟数据。")

h2(doc, "1.3 原有实现的数据层问题")
body(doc, "原有实现把每个环节的表单字段整体序列化成 JSON 文本存进一张阶段表，这种“表里套 JSON”的做法"
          "带来三个问题：一是业务实体（基地、批次、农事、质检、销售）没有主键与外键，数据库无从约束；"
          "二是质检只存一段结论文本，没有“检测项目—检测值—标准限值”的结构化明细，不合格批次无法在"
          "数据库层面被自动拦截；三是没有批次维度与主数据（客户档案、农资台账），既不能校验“累计销量是否"
          "超过产量”，也无法核查“末次施药距采收是否满足安全间隔期”。本次设计正是针对这三点重构数据层。")

doc.add_page_break()

# -----------------------------------------------------------------------------
# 二、需求分析
# -----------------------------------------------------------------------------
h1(doc, "二、需求分析")

h2(doc, "2.1 溯源链条上的关键节点")
body(doc, "溯源的本质是“一条主线、五个节点”。主线是产品批次，五个节点依次是生产基地、种植过程、"
          "加工过程、质量检验、销售出库。每个节点都有明确的责任主体、输入数据和输出凭据，"
          "任何一个节点缺失，链条就断了。")
table(doc,
      ["节点", "责任主体", "输入", "输出 / 留存数据", "在链条中的作用"],
      [["① 生产基地建档", "基地管理员 / 农户", "基地名称、地址、联系人、面积、认证编号", "基地档案、批次档案、初始二维码", "确定“从哪里来”，是责任追溯的起点"],
       ["② 种植过程", "农户 / 农技员", "农事类型、日期、物料与用量、操作员", "种植记录（可多条）", "证明“怎么种出来的”，是农残风险的源头"],
       ["③ 加工过程", "加工企业", "加工环节、时间、投入产出量、负责人", "加工记录（按环节多条）", "衔接初级农产品与商品，记录损耗与加工合规性"],
       ["④ 质量检验", "第三方检测机构", "检测项目、检测值、标准限值、判定", "质检报告（一报告多项目）", "给出“能不能卖”的结论，是准入门槛"],
       ["⑤ 销售出库", "经销商 / 门店", "客户、数量、单价、渠道", "销售记录", "确定“卖给了谁”，是召回的执行依据"]],
      cap="表 2-1　溯源链条关键节点分析",
      widths=[3.0, 3.0, 4.2, 4.4, 4.4], align="left")

body(doc, "从数据视角看，五个节点呈现明显的“一对多汇聚”形态：一个基地对应多个批次，一个批次对应多条"
          "种植、加工记录和多份质检报告，最终对应多条销售记录。因此“批次”成为天然的聚合根，"
          "也是本设计中外键指向的中心。")

h2(doc, "2.2 数据流分析")
body(doc, "数据流图采用 Yourdon 记号：矩形表示外部实体，圆角矩形表示加工，开口矩形表示数据存储，"
          "箭头表示数据流。下面先给出顶层图，再展开为 0 层图。")

h3(doc, "2.2.1 顶层数据流图")
body(doc, "顶层图把整个系统视为一个加工（编号 0），只描述系统与六类外部实体之间的数据交换，"
          "用于界定系统边界：谁能往系统里写数据，系统又向谁输出什么。")
figure(doc, "图1_顶层数据流图.png", "图 2-1　农产品溯源管理系统顶层数据流图", width=15.2)
table(doc,
      ["外部实体", "输入系统的数据流", "系统输出的数据流"],
      [["农户 / 生产基地", "基地备案信息、批次种植计划、农事操作记录", "批次号与溯源二维码、农事提醒"],
       ["加工企业", "加工环节、投料与产出记录", "待加工批次通知"],
       ["质检机构", "检测项目、检测值、判定结论、检测报告", "送检批次清单"],
       ["经销商 / 客户", "销售出库单（客户、数量、单价）", "出库校验结果（是否允许销售）"],
       ["消费者", "按批次号发起的溯源查询请求", "全链路溯源报告（产地、种植、加工、质检）"],
       ["系统管理员", "基地、物料、客户等主数据", "统计报表、不合格批次召回预警"]],
      cap="表 2-2　顶层图数据流说明",
      widths=[4.0, 7.0, 6.0], align="left")

h3(doc, "2.2.2 0 层数据流图")
body(doc, "0 层图把“0 加工”分解为 6 个加工、7 个数据存储。其中 D2“产品批次”是唯一的共享存储，"
          "五个业务加工都要把状态写回 D2（图中橙色虚线表示合并后的“批次状态回写流”）；"
          "“6 溯源查询与统计”不写业务表，只通过视图只读读取 D1—D7，体现读写分离。")
figure(doc, "图2_0层数据流图.png", "图 2-2　农产品溯源管理系统 0 层数据流图", width=15.2)
table(doc,
      ["编号", "加工 / 存储", "说明", "主要输入 → 输出"],
      [["1", "基地与批次建档", "维护基地档案，生成唯一批次号与二维码", "基地信息、种植计划 → D1、D2"],
       ["2", "种植过程记录", "按农事逐条登记，含物料与用量", "农事操作 → D3，回写 D2 状态"],
       ["3", "加工记录登记", "按加工环节登记投入产出", "加工单 → D4，回写 D2 状态"],
       ["4", "质量检验管理", "一报告多项目，自动判定并封存不合格批次", "检测结果 → D5，回写 D2 状态"],
       ["5", "销售出库登记", "校验质检结论与库存上限后出库", "出库单 → D6、D7，回写 D2 状态"],
       ["6", "溯源查询与统计", "按批次号组装时间轴、输出统计报表", "查询请求 → D1—D7 只读 → 溯源报告"],
       ["D2", "产品批次（核心）", "全链路主线，唯一对外溯源键 batch_no", "被 5 个加工引用，被 6 只读"]],
      cap="表 2-3　0 层图加工与数据存储说明",
      widths=[1.4, 4.4, 6.2, 5.6], align="left")

h2(doc, "2.3 功能需求")
body(doc, "按角色梳理功能需求，明确“谁能写、谁只能读”，这也是后续授权设计的依据。")
table(doc,
      ["功能 / 角色", "管理员", "基地(农户)", "加工企业", "质检机构", "经销商", "消费者"],
      [["基地与批次建档", "增删改查", "本基地批次", "—", "—", "—", "—"],
       ["种植记录填报", "查看", "填报/修改", "—", "—", "—", "—"],
       ["加工记录填报", "查看", "—", "填报", "—", "—", "—"],
       ["质检报告录入", "查看", "—", "—", "填报", "—", "—"],
       ["销售出库登记", "查看", "—", "—", "—", "填报", "—"],
       ["批次溯源查询", "全量", "本基地", "本厂", "送检批次", "经手批次", "扫码查看"],
       ["统计报表 / 召回预警", "全量", "本基地", "—", "—", "—", "—"]],
      cap="表 2-4　角色—功能矩阵",
      widths=[4.6, 2.0, 2.2, 2.2, 2.2, 2.0, 1.8], align="left")

h2(doc, "2.4 数据约束与业务规则")
body(doc, "需求分析阶段识别出的业务规则，必须逐条落到数据层，否则规则只存在于“界面提示”里，"
          "换个入口就能绕过。本设计把 8 条规则分别交给唯一键、检查约束、触发器和存储过程实现。")
table(doc,
      ["编号", "业务规则", "实现手段"],
      [["R1", "批次号全库唯一，由“B+种植日期+基地编码+流水号”构成", "uk_batch_no 唯一索引 + 存储过程 sp_create_batch"],
       ["R2", "预计收获日期不得早于种植开始日期", "检查约束 ck_batch_date"],
       ["R3", "存在不合格检测项的批次禁止销售，且自动置为“已封存”", "触发器 trg_qi_after_insert + trg_sales_before_insert"],
       ["R4", "批次累计销售数量不得超过实际产量", "触发器 trg_sales_before_insert（聚合校验 + SIGNAL）"],
       ["R5", "加工产出量不得大于投入量，损耗率不得为负", "检查约束 ck_proc_qty"],
       ["R6", "销售金额 = 数量 × 单价，不允许人工写入", "生成列 amount（STORED）"],
       ["R7", "每个环节的存证哈希必须与前一块哈希串联", "存储过程 sp_append_block + uk_block_hash"],
       ["R8", "一份质检报告的多个检测项目必须按行存储（原子性）", "uk_report_item（report_no, inspect_item）"]],
      cap="表 2-5　业务规则及其在数据库中的落点",
      widths=[1.4, 8.2, 6.4], align="left")

h2(doc, "2.5 非功能需求")
body(doc, "① 性能：消费者扫码溯源为单点查询，要求按批次号查询的响应时间小于 100 ms，"
          "由 uk_batch_no 唯一索引与视图 v_batch_timeline 支撑；后台统计类查询允许在秒级，"
          "通过复合索引 (batch_id, 时间) 与预聚合视图优化。")
body(doc, "② 可扩展：新增“物流运输”“冷链温控”等环节时，只需新增一张以 batch_id 为外键的记录表，"
          "已有表结构与查询视图不受影响。")
body(doc, "③ 安全性：应用账号只授予 SELECT/INSERT/UPDATE/DELETE 与指定存储过程的 EXECUTE 权限，"
          "报表账号仅能读取视图；口令使用 pbkdf2_sha256 加盐哈希，库内不存明文。")
body(doc, "④ 可审计：所有关键操作留存 operator 与时间戳，存证表保留哈希链，可校验历史数据是否被篡改。")

doc.add_page_break()

# -----------------------------------------------------------------------------
# 三、概念结构设计
# -----------------------------------------------------------------------------
h1(doc, "三、概念结构设计")

h2(doc, "3.1 实体识别与属性设计")
body(doc, "在需求分析的基础上抽取实体。识别原则是：凡是有独立生命周期、需要被多次引用、"
          "且自身带有一组属性的对象，才作为实体；仅作为取值范围的（如农事类型、批次状态）用枚举实现，"
          "不单独建实体，以控制模型复杂度。最终得到 9 个实体。")
table(doc,
      ["实体", "说明", "主要属性", "主键"],
      [["生产基地", "农场/合作社，批次的来源", "基地编码、名称、地址、联系人、电话、面积、认证编号", "base_id"],
       ["农资物料", "种子、肥料、农药等投入品", "名称、类别、品牌、登记证号、单位、安全间隔期", "material_id"],
       ["产品批次", "一批次一档案，全链路核心", "批次号、产品名、类别、基地、种植/收获日期、产量、状态、二维码", "batch_id"],
       ["种植记录", "一次农事操作", "农事类型、操作日期、物料、用量、操作员、天气", "record_id"],
       ["加工记录", "一个加工环节", "环节、时间、加工厂、投入量、产出量、负责人", "process_id"],
       ["质检报告", "一个检测项目一行", "报告号、项目、检测值、标准值、判定、机构、检测员、日期", "report_id"],
       ["客户", "销售对象", "名称、类型、联系人、电话、地址、信用等级", "customer_id"],
       ["销售记录", "一次出库", "批次、客户、日期、数量、单价、渠道、单据号", "sales_id"],
       ["溯源存证", "链式哈希区块", "区块高度、批次、环节、数据快照、前块哈希、本块哈希", "block_id"]],
      cap="表 3-1　实体及其主要属性",
      widths=[2.6, 5.2, 6.4, 2.2], align="left")

body(doc, "实体取舍有三点说明。一是把“物料”和“客户”从原系统的文本字段提升为独立实体："
          "同一袋尿素会被多个批次的多次施肥引用，同一个客户也会多次采购，"
          "只有独立建档才能统计用量、核查安全间隔期、排名客户。"
          "二是“物流运输”暂不建实体：题目要求的五个节点不含运输，且现有代码中运输信息只是车辆、司机、"
          "温度几个字段，按同样模式后续追加一张以 batch_id 为外键的表即可。"
          "三是检测标准的版本、限量值没有单独建表，作为“判定快照”留在质检报告中，理由见 4.4.1 节。")

h2(doc, "3.2 各实体局部 E-R 图")
body(doc, "局部 E-R 图用于逐个确认实体的属性完整性。图中矩形为实体，椭圆为属性，"
          "红色椭圆为主键或外键，红色实心矩形为全链路核心实体“产品批次”。")
figure(doc, "图3_各实体E-R图.png", "图 3-1　各实体局部 E-R 图（3×3）", width=15.2)

body(doc, "需要说明的是“质检报告”的建模方式：一份报告包含多个检测项目，若把项目合并成一个字段，"
          "就会出现非原子属性；本设计把“报告-项目”作为一行记录，report_no 相同而 inspect_item 不同，"
          "既保证了 1NF，也使“按项目统计合格率”成为可能。上图中属性采用中文名以便阅读，"
          "其对应的英文字段名见 表 3-1 与附录 B 的数据字典。")

h2(doc, "3.3 全局 E-R 图")
body(doc, "把 9 个实体按联系组合起来，得到全局 E-R 图。图中所有联系都是 1 : N，且都以“产品批次”为枢纽："
          "生产基地拥有批次，批次派生种植、加工、质检、销售、存证五类记录；农资物料被种植记录引用，"
          "客户被销售记录引用。")
figure(doc, "图4_全局E-R图.png", "图 3-2　全局 E-R 图", width=15.2)

table(doc,
      ["联系", "参与实体", "类型", "业务含义", "转换结果"],
      [["拥有", "生产基地 — 产品批次", "1 : N", "一个基地可建多个批次，一个批次只属于一个基地", "product_batch.base_id 外键"],
       ["记录", "产品批次 — 种植记录", "1 : N", "一个批次有多条农事记录", "planting_record.batch_id 外键"],
       ["使用", "农资物料 — 种植记录", "1 : N", "一条农事使用一种物料，一种物料可被多次使用", "planting_record.material_id 外键"],
       ["加工", "产品批次 — 加工记录", "1 : N", "一个批次经历多个加工环节", "processing_record.batch_id 外键"],
       ["检验", "产品批次 — 质检报告", "1 : N", "一个批次可有多份报告、多个检测项目", "quality_inspection.batch_id 外键"],
       ["销售", "产品批次 — 销售记录", "1 : N", "一个批次可分多次售给不同客户", "sales_record.batch_id 外键"],
       ["购买", "客户 — 销售记录", "1 : N", "一个客户可多次采购，一次出库只对一个客户", "sales_record.customer_id 外键"],
       ["存证", "产品批次 — 溯源存证", "1 : N", "每个环节生成一个区块，按批次可查全链", "trace_block.batch_id 外键"]],
      cap="表 3-2　全局 E-R 图中的联系说明",
      widths=[2.0, 4.6, 1.6, 6.0, 4.2], align="left")

h2(doc, "3.4 “批次”在链条中的核心作用")
body(doc, "从全局 E-R 图可以看到，“产品批次”是唯一与五类记录同时相连的实体，它的枢纽地位体现在四个层面：")
body(doc, "① 业务层面：批次是“同一块地、同一茬、同一套管理措施”的最小单位，"
          "只有以批次为单位，种植记录与质检结论才能对应到具体产品，而不是笼统地对应到“番茄”这个品类。")
body(doc, "② 数据层面：batch_no 是面向消费者的唯一溯源入口，扫码即定位一个批次，"
          "进而在 O(log n) 时间内通过外键索引取到全部环节记录，避免了原先按 product_code 遍历全部阶段的低效做法。")
body(doc, "③ 状态层面：批次承载状态机（种植中→待加工→加工中→待质检→已入库→已售罄／已封存），"
          "状态由质检与销售事件驱动，使“不合格即封存”“售完即结批”成为数据库自动行为。")
body(doc, "④ 统计层面：产量、损耗率、合格率、售出率等指标都以批次为分母，"
          "批次表与明细表的分离保证了统计口径唯一。")

doc.add_page_break()

# -----------------------------------------------------------------------------
# 四、逻辑结构设计
# -----------------------------------------------------------------------------
h1(doc, "四、逻辑结构设计")

h2(doc, "4.1 E-R 图向关系模式的转换规则")
body(doc, "本设计严格按以下五条规则转换：")
body(doc, "（1）每个实体转换为一个关系模式，实体的属性成为关系的属性，实体的键成为关系的键；"
          "（2）1 : N 联系不单独建表，把“1 端”的主键作为外键放入“N 端”，联系本身的属性（如本设计中没有）也放入 N 端；"
          "（3）M : N 联系必须单独建表，但在本设计中，“种植记录—物料”看似多对多，"
          "实际一条农事只使用一种物料（复配用药可拆成多条记录），因此按 1 : N 处理，避免不必要的连接表；"
          "（4）复合属性一律拆分为原子属性（如“地址”不再拆分为省市区，因业务不需要按行政区统计）；"
          "（5）派生属性不进入逻辑模式：销售金额 amount 由“数量×单价”导出，逻辑上不存储，"
          "仅在物理实现时用生成列落地。")

h2(doc, "4.2 关系模式")
body(doc, "按上述规则转换后得到 9 个关系模式，属性下划线表示主键（与表 4-1 的物理主键一致）。")
schema(doc, "production_base", [("base_id", True), ("base_code", False), ("base_name", False),
                               ("address", False), ("contact_person", False), ("contact_phone", False),
                               ("area_mu", False), ("cert_no", False), ("created_at", False),
                               ("updated_at", False)],
       note="候选键：base_code；无外键。")
schema(doc, "material", [("material_id", True), ("material_name", False), ("material_type", False),
                         ("brand", False), ("reg_no", False), ("unit", False),
                         ("safety_interval_days", False)],
       note="候选键：(material_name, brand)；无外键。")
schema(doc, "product_batch", [("batch_id", True), ("batch_no", False), ("product_name", False),
                              ("category", False), ("base_id", False), ("planting_start_date", False),
                              ("expected_harvest_date", False), ("actual_harvest_date", False),
                              ("planned_qty", False), ("actual_qty", False), ("batch_status", False),
                              ("qr_code", False), ("remark", False), ("created_at", False), ("updated_at", False)],
       note="候选键：batch_no；外键：base_id → production_base(base_id)。")
schema(doc, "planting_record", [("record_id", True), ("batch_id", False), ("farm_type", False),
                                ("operation_date", False), ("material_id", False), ("dosage", False),
                                ("operator", False), ("weather", False), ("remark", False),
                                ("created_at", False)],
       note="外键：batch_id → product_batch，material_id → material。")
schema(doc, "processing_record", [("process_id", True), ("batch_id", False), ("process_stage", False),
                                  ("process_time", False), ("factory_name", False), ("input_qty", False),
                                  ("output_qty", False), ("manager", False), ("remark", False),
                                  ("created_at", False)],
       note="外键：batch_id → product_batch。")
schema(doc, "quality_inspection", [("report_id", True), ("report_no", False), ("batch_id", False),
                                   ("inspect_item", False), ("inspect_value", False), ("standard_value", False),
                                   ("inspect_result", False), ("agency", False), ("inspector", False),
                                   ("inspect_date", False), ("report_file", False), ("created_at", False)],
       note="候选键：(report_no, inspect_item)；外键：batch_id → product_batch。")
schema(doc, "customer", [("customer_id", True), ("customer_name", False), ("customer_type", False),
                         ("contact_person", False), ("contact_phone", False), ("address", False),
                         ("credit_level", False), ("created_at", False)],
       note="候选键：customer_name；无外键。")
schema(doc, "sales_record", [("sales_id", True), ("batch_id", False), ("customer_id", False),
                             ("sales_date", False), ("quantity", False), ("unit_price", False),
                             ("channel", False), ("invoice_no", False), ("operator", False),
                             ("created_at", False)],
       note="外键：batch_id → product_batch，customer_id → customer；候选键：invoice_no。"
            "销售金额为派生属性，不进入逻辑模式（物理实现用生成列）。")
schema(doc, "trace_block", [("block_id", True), ("block_index", False), ("batch_id", False),
                            ("stage_type", False), ("data_json", False), ("prev_hash", False),
                            ("data_hash", False), ("created_at", False)],
       note="候选键：block_index、data_hash；外键：batch_id → product_batch。")

h2(doc, "4.3 函数依赖分析")
body(doc, "为使范式判定有据可依，先列出各模式的函数依赖集 F（“→”左侧为决定因素）。")
body(doc, "F1（生产基地）：base_id → 全部属性；base_code → base_id，base_code → base_name，"
          "base_code → address …（base_code 为候选键）", indent=True)
body(doc, "F2（农资物料）：material_id → 全部属性；(material_name, brand) → material_id，"
          "进而决定 material_type、reg_no、unit、safety_interval_days", indent=True)
body(doc, "F3（产品批次）：batch_id → 全部属性；batch_no → batch_id。"
          "注意 base_id 只是外键，base_name、base_address 不出现，故不存在 base_id → base_name 的传递依赖", indent=True)
body(doc, "F4（种植记录）：record_id → 全部属性；{batch_id, operation_date, farm_type, material_id} 可唯一确定一条"
          "农事，但同一批次同日同类型可发生多次（如两次施药），故不设它为候选键，而采用代理键 record_id", indent=True)
body(doc, "F5（加工记录）：process_id → 全部属性", indent=True)
body(doc, "F6（质检报告）：report_id → 全部属性；(report_no, inspect_item) → report_id", indent=True)
body(doc, "F7（客户）：customer_id → 全部属性；customer_name → customer_id", indent=True)
body(doc, "F8（销售记录）：sales_id → 全部属性；invoice_no → sales_id", indent=True)
body(doc, "F9（溯源存证）：block_id → 全部属性；block_index → block_id；data_hash → block_id", indent=True)

h2(doc, "4.4 范式判定")
body(doc, "逐个模式检查：所有属性是否原子（1NF）；非主属性是否完全依赖于候选键（2NF）；"
          "是否存在非主属性对候选键的传递依赖（3NF）；每个决定因素是否都是候选键（BCNF）。")
table(doc,
      ["关系模式", "候选键", "范式判定", "判定依据"],
      [["production_base", "base_id、base_code", "BCNF", "属性均原子；无不含候选键的决定因素"],
       ["material", "material_id、(material_name, brand)", "BCNF", "同上；safety_interval_days 完全由物料决定"],
       ["product_batch", "batch_id、batch_no", "BCNF", "基地名称/地址已外移到 production_base，消除传递依赖"],
       ["planting_record", "record_id", "BCNF", "物料名称、单位已外移到 material，记录中只存 material_id"],
       ["processing_record", "process_id", "BCNF", "所有属性直接描述该加工环节"],
       ["quality_inspection", "report_id、(report_no, inspect_item)", "3NF", "判定结论 inspect_result 作为“检测机构出具的结论”保留，见 4.4.1 说明"],
       ["customer", "customer_id、customer_name", "BCNF", "属性均直接依赖客户"],
       ["sales_record", "sales_id、invoice_no", "BCNF", "客户名称已外移；金额为派生属性，未进入逻辑模式"],
       ["trace_block", "block_id、block_index、data_hash", "BCNF", "哈希链属性直接描述区块"]],
      cap="表 4-1　各关系模式的范式判定",
      widths=[3.6, 4.4, 1.8, 6.6], align="left")

h3(doc, "4.4.1 关于质检判定字段的说明")
body(doc, "严格按函数依赖定义，若把 inspect_result 视为由 (inspect_value, standard_value) 比较得出的结果，"
          "则存在非平凡函数依赖 {inspect_value, standard_value} → inspect_result，而左部不是超键，"
          "该表只能达到 3NF 而非 BCNF。本设计对此的处理是：")
body(doc, "① 语义上，inspect_result 是检测机构依据当时执行的标准版本、品种限量、判定规则出具的"
          "“结论性事实”，同一检测值在不同标准版本下可能得出不同判定，因此它与两个字符串属性之间"
          "并不构成严格函数依赖，保留它是为了保证历史报告“结论不被重算改写”；")
body(doc, "② 物理上通过触发器使用该字段驱动批次封存，如果用视图实时比较字符串（如“0.008 mg/kg”与"
          "“≤0.02 mg/kg”）既不可靠也无法处理区间型限值；")
body(doc, "③ 若要把判定规则也纳入模型，应再增加 inspection_standard（标准号、项目、限值、生效日期）"
          "与数值型字段 value_num、unit，用视图生成判定，这属于后续优化方向。")
body(doc, "这一处“受控冗余”是设计权衡的结果，而非疏忽；报告中如实说明，便于评阅时判断取舍是否合理。")

h2(doc, "4.5 未规范化设计的反例与分解")
body(doc, "为了说明为什么要拆成 9 张表，下面给出一个“一眼看上去很方便”的反例：把所有信息放进一张"
          "“溯源大表”，字段包括批次号、产品名、基地名称、基地地址、联系人、农事记录串、物料串、"
          "检测项目串、检测结果串、客户名称、客户电话、销售数量……")
table(doc,
      ["问题", "具体表现", "后果"],
      [["违反 1NF", "“农事记录串”“检测项目串”把多条记录塞进一个字段（如“施肥:尿素150kg;打药:多菌灵2.5kg”）", "无法按项目查询、无法建索引、无法统计"],
       ["违反 2NF", "若以 (批次号, 检测项目) 为复合主键，则基地名称、地址只依赖批次号", "产生部分依赖，更新基地信息需改多行"],
       ["违反 3NF", "基地编号 → 基地名称、地址；客户编号 → 客户电话，均为传递依赖", "基地搬迁、客户换号时易出现前后不一致"],
       ["插入异常", "新基地尚未建批次时无处安放基地信息", "只能插入空批次占位，产生垃圾数据"],
       ["删除异常", "删除某批次的销售行会连带丢失客户联系方式", "客户档案随交易记录消失"],
       ["更新异常", "同一基地名称在几十行中重复存储", "改一处漏一处，数据自相矛盾"]],
      cap="表 4-2　未规范化“溯源大表”的典型问题",
      widths=[2.4, 7.6, 6.4], align="left")

body(doc, "按“一事一地”的原则分解后：基地信息独立成表（消除传递依赖），物料独立成表（消除物料名称、单位的"
          "重复），检测项目按行存储（满足 1NF），客户独立成表（消除客户电话的传递依赖），销售金额改为生成列"
          "（消除派生数据不一致）。分解的结果就是 4.2 节的 9 个关系模式，既满足 3NF/BCNF，"
          "也保留了完整的语义。")

h2(doc, "4.6 关系表清单")
body(doc, "全部关系表（含沿用现有代码的 users 表）如下，共 10 张。")
table(doc,
      ["序号", "表名", "中文名", "主键", "外键", "记录内容", "预估量级"],
      [["1", "production_base", "生产基地", "base_id", "—", "基地档案", "百级"],
       ["2", "material", "农资物料", "material_id", "—", "种子/肥料/农药台账", "百级"],
       ["3", "product_batch", "产品批次", "batch_id", "base_id", "批次主档与状态", "万级/年"],
       ["4", "planting_record", "种植记录", "record_id", "batch_id、material_id", "逐条农事操作", "十万级/年"],
       ["5", "processing_record", "加工记录", "process_id", "batch_id", "逐环节加工", "十万级/年"],
       ["6", "quality_inspection", "质检报告", "report_id", "batch_id", "一报告多项目明细", "十万级/年"],
       ["7", "customer", "客户", "customer_id", "—", "客户档案", "千级"],
       ["8", "sales_record", "销售记录", "sales_id", "batch_id、customer_id", "逐笔出库", "十万级/年"],
       ["9", "trace_block", "溯源存证", "block_id", "batch_id", "链式哈希区块", "百万级/年"],
       ["10", "users", "系统用户", "id", "—", "账号、角色、机构（沿用现有）", "千级"]],
      cap="表 4-3　关系表清单",
      widths=[1.2, 4.0, 2.4, 2.2, 3.6, 4.4, 2.2], align="left", font_size=9)

doc.add_page_break()

# -----------------------------------------------------------------------------
# 五、物理设计与实现
# -----------------------------------------------------------------------------
h1(doc, "五、物理设计与实现")

h2(doc, "5.1 物理设计要点")
body(doc, "（1）存储引擎与字符集：全部表使用 InnoDB（支持事务、行级锁、外键），字符集 utf8mb4、"
          "排序规则 utf8mb4_0900_ai_ci，确保中文与 emoji 不出现截断；")
body(doc, "（2）主键策略：主档表用 INT UNSIGNED 自增代理键（避免业务键变更引发级联更新），"
          "明细表用 BIGINT UNSIGNED 自增（预留千万级增长），业务键（batch_no、base_code、report_no）"
          "另建唯一索引；")
body(doc, "（3）数据类型：计量用 DECIMAL（如 DECIMAL(12,2) 表示 kg，避免浮点误差）；金额 DECIMAL(10,2)；"
          "日期 DATE、时间 DATETIME；有限取值用 ENUM（批次状态、农事类型、检测结论），既省空间又自带约束；")
body(doc, "（4）约束：主键、唯一键、外键、CHECK 四类约束全部显式声明；外键按语义选择 CASCADE/RESTRICT，"
          "例如删除批次时级联删除其明细（CASCADE），但删除客户时若仍有销售记录则拒绝（RESTRICT）；")
body(doc, "（5）派生数据：销售金额用 GENERATED ALWAYS AS (quantity * unit_price) STORED 实现，"
          "由数据库保证一致性，应用层无法写入错误金额；")
body(doc, "（6）命名规范：表名小写加下划线，主键统一“表意_id”，外键与主键同名，索引 uk_/idx_/fk_/ck_ 前缀，"
          "便于用 information_schema 批量巡检。")

h2(doc, "5.2 建库与建表")
body(doc, "建库语句显式指定字符集与排序规则，避免继承服务器默认值导致的乱码问题。")
code(doc, '''DROP DATABASE IF EXISTS `agri_trace`;
CREATE DATABASE `agri_trace`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE `agri_trace`;''')

body(doc, "核心表 product_batch 的建表语句如下（完整脚本见附录 A 的 01_agri_trace_schema.sql）：")
code(doc, '''CREATE TABLE `product_batch` (
  `batch_id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '批次ID',
  `batch_no` VARCHAR(32) NOT NULL COMMENT '批次号',
  `product_name` VARCHAR(100) NOT NULL COMMENT '产品名称',
  `category` VARCHAR(32) NOT NULL COMMENT '产品类别',
  `base_id` INT UNSIGNED NOT NULL COMMENT '所属基地ID',
  `planting_start_date` DATE NOT NULL COMMENT '种植开始日期',
  `expected_harvest_date` DATE NOT NULL COMMENT '预计收获日期',
  `actual_harvest_date` DATE NULL COMMENT '实际采收日期',
  `planned_qty` DECIMAL(12,2) NOT NULL DEFAULT 0.00 COMMENT '计划产量kg',
  `actual_qty` DECIMAL(12,2) NULL COMMENT '实际可售量kg',
  `batch_status` ENUM('种植中','待加工','加工中','待质检','已入库','已售罄','已封存')
      NOT NULL DEFAULT '种植中' COMMENT '批次状态',
  `qr_code` VARCHAR(255) NULL COMMENT '溯源二维码地址',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
      ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`batch_id`),
  UNIQUE KEY `uk_batch_no` (`batch_no`),
  KEY `idx_batch_base` (`base_id`),
  KEY `idx_batch_status_date` (`batch_status`, `planting_start_date`),
  CONSTRAINT `fk_batch_base` FOREIGN KEY (`base_id`)
      REFERENCES `production_base` (`base_id`)
      ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT `ck_batch_date` CHECK (`expected_harvest_date`
      >= `planting_start_date`),
  CONSTRAINT `ck_batch_qty` CHECK (`planned_qty` >= 0
      AND (`actual_qty` IS NULL OR `actual_qty` >= 0))
) ENGINE = InnoDB COMMENT = '产品批次表（溯源链核心）';''')

body(doc, "销售表中金额字段的写法值得注意：它不接收 INSERT 值，任何写入都会被数据库忽略并由表达式计算，"
          "从根上杜绝“金额与数量单价不一致”。")
code(doc, '''`amount` DECIMAL(14,2) GENERATED ALWAYS AS
    (ROUND(`quantity` * `unit_price`, 2)) STORED COMMENT '销售金额（生成列）',''')

body(doc, "执行建库建表脚本后共创建 10 张表，可通过 information_schema 核对：")
code(doc, '''SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'agri_trace';
-- 结果：10''')

h2(doc, "5.3 索引设计")
body(doc, "索引围绕三类访问路径设计：按业务键单点查询（扫码溯源）、按批次取明细并排序（时间轴）、"
          "按状态与日期做后台筛选（批次列表、超期预警）。")
table(doc,
      ["表", "索引名", "类型", "字段", "支撑的查询"],
      [["product_batch", "uk_batch_no", "唯一", "batch_no", "消费者扫码溯源（单点）"],
       ["product_batch", "idx_batch_base", "普通", "base_id", "按基地查批次、外键校验"],
       ["product_batch", "idx_batch_status_date", "联合", "batch_status, planting_start_date", "后台按状态+时间筛选、超期预警"],
       ["planting_record", "idx_pr_batch_date", "联合", "batch_id, operation_date", "取某批次农事并按时间排序"],
       ["processing_record", "idx_proc_batch_time", "联合", "batch_id, process_time", "加工时间轴"],
       ["quality_inspection", "uk_report_item", "唯一", "report_no, inspect_item", "防重复录入，支持按报告取明细"],
       ["quality_inspection", "idx_qi_result", "联合", "inspect_result, inspect_date", "合格率统计、召回清单"],
       ["sales_record", "idx_sales_batch_date", "联合", "batch_id, sales_date", "批次销量累计与校验"],
       ["trace_block", "uk_block_index / uk_block_hash", "唯一", "block_index / data_hash", "链式校验、按高度取块"],
       ["material", "uk_material", "唯一", "material_name, brand", "物料去重"]],
      cap="表 5-1　主要索引设计",
      widths=[4.0, 4.6, 1.4, 4.6, 4.6], align="left", font_size=9)

body(doc, "索引取舍说明：明细表不建“低选择度单列索引”（如 farm_type、process_stage），因为这类字段"
          "取值少、区分度低，优化器通常不会使用；而是把高选择度的 batch_id 放在联合索引最左列，"
          "既服务外键校验，又服务时间排序，避免额外 filesort。")

h2(doc, "5.4 视图设计")
body(doc, "视图承担两件事：把多表连接与业务口径固化下来，让应用层不再写重复 SQL；"
          "对报表账号只暴露视图，隐藏明细表中的敏感字段。")
table(doc,
      ["视图", "作用", "服务对象"],
      [["v_batch_overview", "批次一屏概览：基地、记录数、质检结论、销量与售出率", "后台批次列表"],
       ["v_batch_timeline", "种植/加工/质检/销售四段合并为统一时间轴", "消费者 H5 溯源页"],
       ["v_batch_trace_json", "用 JSON_OBJECT/JSON_ARRAYAGG 直接输出整链 JSON", "开放接口 / 小程序"],
       ["v_base_output_stats", "按基地统计批次数、产量达成率、合格/不合格批次数", "管理端看板"],
       ["v_quality_fail_list", "不合格批次清单及流向客户", "召回与监管报送"]],
      cap="表 5-2　视图清单",
      widths=[4.6, 8.4, 3.4], align="left")

body(doc, "以 v_batch_timeline 为例，它把四张明细表 UNION ALL 成一张“环节—日期—事项—详情”的宽表，"
          "排序后即为消费者看到的时间轴：")
code(doc, '''SELECT b.batch_no, 1 AS stage_order, '种植' AS stage, p.operation_date AS happen_date,
       p.farm_type AS item,
       CONCAT('物料：', COALESCE(m.material_name,'无'), '；操作员：', p.operator) AS detail
  FROM planting_record p
  JOIN product_batch b ON b.batch_id = p.batch_id
  LEFT JOIN material m ON m.material_id = p.material_id
UNION ALL
SELECT b.batch_no, 3, '质检', q.inspect_date, q.inspect_item,
       CONCAT('检测值 ', q.inspect_value, '（标准 ', q.standard_value, '）→ ', q.inspect_result)
  FROM quality_inspection q
  JOIN product_batch b ON b.batch_id = q.batch_id;''')

h2(doc, "5.5 触发器、存储过程与函数")
body(doc, "把“不能卖不合格批次”“不能超卖”这类强规则交给数据库，即使应用层有 bug 或被直接连接数据库，"
          "脏数据也进不来。")
table(doc,
      ["对象", "类型", "作用"],
      [["fn_batch_quality", "函数", "按检测明细汇总批次结论：未质检 / 合格 / 不合格"],
       ["fn_batch_sold_qty", "函数", "批次累计销量（供视图与校验复用）"],
       ["trg_sales_before_insert", "触发器", "校验批次存在、未封存、无不合格项、累计销量不超产量"],
       ["trg_sales_after_insert", "触发器", "售完自动把批次置为“已售罄”"],
       ["trg_qi_after_insert", "触发器", "出现不合格项立即封存批次；合格且待质检则允许入库"],
       ["sp_create_batch", "存储过程", "按规则生成唯一批次号并建档，返回批次号"],
       ["sp_trace_batch", "存储过程", "一批次一查询，返回 5 个结果集（批次/种植/加工/质检/销售）"],
       ["sp_append_block", "存储过程", "计算 SHA-256 并与前块哈希串联，实现链式存证"],
       ["ev_overdue_batch_warn", "事件", "每天 02:00 扫描“已过预计收获日期仍未采收”的批次并写入预警标记"],
       ["ev_quality_sweep", "事件", "每小时巡检质检明细，把存在不合格项却未封存的批次强制封存（触发器兜底）"]],
      cap="表 5-3　可编程对象清单",
      widths=[4.4, 2.2, 9.0], align="left")

body(doc, "销售出库校验触发器的核心逻辑如下（完整脚本见 03_triggers_procedures.sql）：")
code(doc, '''CREATE TRIGGER `trg_sales_before_insert`
BEFORE INSERT ON `sales_record`
FOR EACH ROW
BEGIN
    DECLARE v_status VARCHAR(10);
    DECLARE v_actual DECIMAL(12,2);
    DECLARE v_sold   DECIMAL(14,2);
    DECLARE v_quality VARCHAR(10);

    SELECT `batch_status`, `actual_qty` INTO v_status, v_actual
      FROM `product_batch` WHERE `batch_id` = NEW.`batch_id`;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：批次不存在';
    END IF;
    IF v_status = '已封存' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：批次已封存（质检不合格或被召回）';
    END IF;

    SET v_quality = `fn_batch_quality`(NEW.`batch_id`);
    IF v_quality = '不合格' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：该批次存在不合格检测项，禁止出库';
    END IF;

    SELECT COALESCE(SUM(`quantity`), 0) INTO v_sold
      FROM `sales_record` WHERE `batch_id` = NEW.`batch_id`;

    IF v_actual IS NOT NULL AND v_sold + NEW.`quantity` > v_actual THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：累计销量已超过该批次实际产量';
    END IF;
END''')

body(doc, "存证存储过程用 SHA2 计算哈希并与前块串联，任何历史数据被修改都会导致后续哈希对不上，"
          "便于做完整性校验：")
code(doc, '''INSERT INTO `trace_block` (`block_index`, `batch_id`, `stage_type`, `data_json`, `prev_hash`, `data_hash`)
VALUES (v_idx, v_batch_id, p_stage, p_data, v_prev,
        SHA2(CONCAT(v_idx, v_prev, CAST(p_data AS CHAR)), 256));''')

h2(doc, "5.6 事件调度设计")
body(doc, "触发器解决的是“写入那一刻”的规则，而“每天检查一次有没有超期批次”“每小时扫一遍有没有漏封存的不合格批次”"
          "属于按时间自动执行的任务。这类需求若放进应用层定时脚本，一旦服务停摆就失效；"
          "放进数据库的 EVENT 则随实例运行，且与数据同库、无需跨服务协调。")
body(doc, "事件 1（超期预警）：每天凌晨 02:00 扫描“预计收获日期已过、状态仍为种植中或待加工”的批次，"
          "在 remark 上追加“【系统预警】”标记；同一批次只打一次标记，避免重复污染备注。")
code(doc, '''CREATE EVENT `ev_overdue_batch_warn`
ON SCHEDULE EVERY 1 DAY
STARTS DATE_ADD(CURDATE(), INTERVAL 1 DAY) + INTERVAL '2:00' HOUR_MINUTE
ON COMPLETION PRESERVE ENABLE
DO
BEGIN
    UPDATE `product_batch`
       SET `remark` = CONCAT(COALESCE(`remark`, ''), '【系统预警】已超预计收获日期')
     WHERE `expected_harvest_date` < CURDATE()
       AND `batch_status` IN ('种植中', '待加工')
       AND (`remark` IS NULL OR `remark` NOT LIKE '%【系统预警】%');
END''')
body(doc, "事件 2（不合格批次封存兜底）：每小时巡检质检明细，只要存在“不合格”行而批次尚未封存，就强制改为“已封存”。"
          "它相当于 trg_qi_after_insert 的第二道防线——即使有人用批量导入、历史数据补录等方式绕过了触发器，"
          "不合格产品也无法继续流通。")
code(doc, '''CREATE EVENT `ev_quality_sweep`
ON SCHEDULE EVERY 1 HOUR
STARTS DATE_ADD(NOW(), INTERVAL 1 HOUR)
ON COMPLETION PRESERVE ENABLE
DO
BEGIN
    UPDATE `product_batch` b
      JOIN (SELECT DISTINCT `batch_id` FROM `quality_inspection`
             WHERE `inspect_result` = '不合格') q
        ON q.`batch_id` = b.`batch_id`
       SET b.`batch_status` = '已封存'
     WHERE b.`batch_status` <> '已封存';
END''')
body(doc, "创建事件前需确认调度器已开启（SET GLOBAL event_scheduler = ON），否则事件虽在，却不会被触发。"
          "执行 07_events.sql 后，两个事件均为 ENABLED 状态。")
shot(doc, "截图1_事件清单.png", "图 5-1　事件调度器状态与两个事件的执行计划（SHOW EVENTS）",
     width=15.4, hint="[待插入截图] 请截 SHOW EVENTS FROM agri_trace; 的结果（2 个事件、状态 ENABLED）")

h2(doc, "5.7 安全性与运维")
body(doc, "按最小权限原则拆两个账号：应用账号 trace_app 拥有业务表的增删改查与三个存储过程的执行权；"
          "报表账号 trace_bi 只能读取 5 个视图，拿不到身份证、电话等明细。")
code(doc, '''CREATE USER 'trace_app'@'localhost' IDENTIFIED BY 'TraceApp@2026';
GRANT SELECT, INSERT, UPDATE, DELETE ON `agri_trace`.* TO 'trace_app'@'localhost';
GRANT EXECUTE ON PROCEDURE `agri_trace`.`sp_create_batch` TO 'trace_app'@'localhost';

CREATE USER 'trace_bi'@'localhost' IDENTIFIED BY 'TraceBi@2026';
GRANT SELECT ON `agri_trace`.`v_batch_overview`    TO 'trace_bi'@'localhost';
GRANT SELECT ON `agri_trace`.`v_batch_timeline`    TO 'trace_bi'@'localhost';''')

body(doc, "备份采用“每日全量 + binlog 增量”：全量用 mysqldump --single-transaction --routines --triggers，"
          "保证在不停机的情况下获得一致快照；溯源数据属于“只增不改”的存证型数据，"
          "备份文件应异地保留 30 天，便于事后核验。")

h2(doc, "5.8 模拟数据的生成与导入")
body(doc, "课程设计要求每张表不少于 50 条数据。为使数据既能“撑起条数”又符合业务逻辑，模拟数据按以下规则构造："
          "基地覆盖全国 20 余个主产区并按作物命名（寿光蔬菜、洛川苹果、赣南脐橙等），批次与基地的作物保持一致；"
          "批次状态按时间线分布（种植中、待加工、加工中、已入库、已售罄、已封存），"
          "使每条查询都能查到有业务含义的结果；存证区块全部通过 sp_append_block 逐块追加，保证哈希链真实串联。")
table(doc,
      ["数据表", "记录数", "说明"],
      [["production_base（生产基地）", "56", "覆盖 20 余个主产区，含基地编码、面积、认证编号"],
       ["material（农资物料）", "56", "种子、肥料、农药三类，农药登记安全间隔期 7—21 天"],
       ["product_batch（产品批次）", "60", "6 种状态齐备，批次 2、6 为违规批次，批次 1 已售罄"],
       ["planting_record（种植记录）", "366", "每批次 5—8 条农事，整地→播种→施肥→灌溉→防治→采收"],
       ["processing_record（加工记录）", "121", "清洗→分级→包装，投入产出逐环递减"],
       ["quality_inspection（质检明细）", "120", "一报告多项目：农残、重金属、硝酸盐等"],
       ["customer（客户）", "56", "商超、批发商、餐饮、电商、个人消费者五类"],
       ["sales_record（销售记录）", "77", "含售罄批次的整批出清与入库批次的分批出货"],
       ["trace_block（存证区块）", "167", "由存储过程生成，prev_hash 与前块 data_hash 串联"],
       ["users（系统用户）", "60", "7 种角色，密码以哈希存储"]],
      cap="表 5-5　模拟数据规模（每表均不少于 50 条）",
      widths=[6.2, 2.0, 8.6], align="left", font_size=9)

body(doc, "数据导入脚本 04_seed_data.sql 用单个事务包裹全量插入，任一条失败即整体回滚，不会留下“半套数据”。"
          "插入语句以多行 VALUES 批量写入，兼顾可读性与导入速度，例如生产基地与种植记录：")
code(doc, '''INSERT INTO `production_base`
    (`base_id`, `base_code`, `base_name`, `address`, `contact_person`, `contact_phone`, `area_mu`, `cert_no`)
VALUES
    (1, 'SD-0001', '寿光绿源蔬菜种植基地', '山东省潍坊市寿光市稻田镇崔岭西村', '王建国', '13864612345', 320.00, 'GAP-SD-2025-0117'),
    (2, 'HN-0002', '中牟恒丰果蔬专业合作社', '河南省郑州市中牟县姚家镇', '李秀兰', '13937112233', 480.00, 'GAP-HN-2025-0244'),
    ...;

INSERT INTO `planting_record`
    (`batch_id`, `farm_type`, `operation_date`, `material_id`, `dosage`, `operator`, `weather`, `remark`)
VALUES
    (1, '整地',   '2026-03-01', NULL, NULL,    '王建国', '晴', '深翻 25cm，施入底肥'),
    (1, '播种',   '2026-03-02', 5,    0.982,   '张国栋', '阴', '育苗移栽/直播'),
    (1, '施肥',   '2026-03-19', 8,    381.359, '张国栋', '晴', '追肥'),
    ...;''')

body(doc, "导入完成后逐表核对行数，10 张表全部满足不少于 50 条的要求：")
shot(doc, "截图2_各表行数.png", "图 5-2　导入后各表记录数核对（每表 ≥50 条）",
     width=15.4, hint="[待插入截图] 请截 04_seed_data.sql 末尾的“数据表 / 记录数”核对结果（10 行）")

h2(doc, "5.9 典型查询与运行结果")
body(doc, "10 条查询覆盖三类典型需求：消费者溯源（1—2）、业务核查与统计（3—8）、运维巡检与召回（9—10）。"
          "查询全部落到视图或索引上，避免在应用层做多表拼装。")
table(doc,
      ["编号", "查询主题", "主要对象", "结果要点"],
      [["Q1", "按批次号输出全链路时间轴", "v_batch_timeline", "批次 1 共 15 条：种植 6、加工 3、质检 3、销售 3"],
       ["Q2", "一次返回整链 JSON", "v_batch_trace_json", "单行 JSON，含基地、种植、加工、质检、销售五段"],
       ["Q3", "批次一屏概览", "v_batch_overview", "60 行，含记录数、质检结论、销量与售出率"],
       ["Q4", "安全间隔期风险核查", "planting_record + material", "识别 2 个风险批次（施药距采收 7 天 < 21 天）"],
       ["Q5", "加工综合损耗率", "processing_record（窗口函数）", "42 个有加工记录的批次，损耗率 0.57%—6.90%"],
       ["Q6", "客户销售额排名", "sales_record + customer（RANK）", "56 个客户按销售额排名（并列同名次）"],
       ["Q7", "月度质检项合格率", "quality_inspection", "按月份、检测项目统计合格率"],
       ["Q8", "基地产量与合格率", "v_base_output_stats", "按基地统计批次数、产量达成率、不合格批次数"],
       ["Q9", "数据一致性巡检", "多表反查", "有销售无质检、已采收无加工均无结果；超期未采收 10 个批次"],
       ["Q10", "不合格批次与流向（召回清单）", "v_quality_fail_list", "2 个批次 3 条不合格明细，均已封存、未出库"]],
      cap="表 5-6　10 条典型查询清单",
      widths=[1.3, 5.6, 5.6, 6.0], align="left", font_size=9)

body(doc, "查询 1 是消费者扫码看到的那一屏，它把四段链路压成同一条时间轴，按发生日期排序：")
code(doc, '''SELECT `stage`, `happen_date`, `item`, `detail`
  FROM `v_batch_timeline`
 WHERE `batch_no` = 'B20260301-SD-0001-01'
 ORDER BY `happen_date`, `stage_order`;''')
body(doc, "运行结果（节选）：种植段 6 条（整地、播种、施肥、灌溉、病虫害防治、采收），"
          "加工段 3 条（清洗、分级、包装），质检段 3 条（毒死蜱残留、铅、硝酸盐），销售段 3 条，共 15 条记录，"
          "日期严格递增，消费者一次下拉即可看到从种到卖的全过程。")
shot(doc, "截图3_查询1时间轴.png", "图 5-3　查询 1 运行结果：批次 1 的全链路时间轴",
     width=15.4, hint="[待插入截图] 请截查询 1 的结果表格（15 行，四列：环节/发生日期/事项/详情）")

body(doc, "查询 4 用一条 SQL 把“施药日期—安全间隔期—采收日期”三者比对起来，直接给出风险判定，"
          "无需应用层计算。示例数据中恰好有两批黄瓜踩线：")
code(doc, '''SELECT b.`batch_no`, b.`product_name`, m.`material_name` AS `农药名称`,
       p.`operation_date` AS `施药日期`, m.`safety_interval_days` AS `安全间隔期(天)`,
       COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`) AS `采收日期`,
       DATEDIFF(COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`), p.`operation_date`) AS `实际间隔(天)`,
       CASE WHEN DATEDIFF(COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`), p.`operation_date`)
                 < m.`safety_interval_days` THEN '风险：间隔不足' ELSE '合规' END AS `判定`
  FROM `planting_record` p
  JOIN `product_batch` b ON b.`batch_id` = p.`batch_id`
  JOIN `material` m ON m.`material_id` = p.`material_id`
 WHERE m.`material_type` = '农药'
 ORDER BY `判定` DESC, b.`batch_no`;''')
body(doc, "结果是 58 条“合规”、2 条“风险：间隔不足”——批次 B20260305-SD-0001-02 与 B20260315-HN-0002-03 "
          "均在采收前 7 天施用了毒死蜱（安全间隔期 21 天）。这两个批次的后续质检结论为不合格，并被触发器自动封存，"
          "形成“规则可查—结果可证—状态联动”的闭环。")
shot(doc, "截图4_查询4风险.png", "图 5-4　查询 4 运行结果：2 个安全间隔期不足的风险批次",
     width=15.4, hint="[待插入截图] 请截查询 4 结果中“判定=风险：间隔不足”的两行（可滚到表格顶部/底部截取）")

body(doc, "查询 10 面向召回：把不合格明细连同基地、批次状态、已售客户一起列出，一眼看出“有没有流出去”。"
          "示例数据中的两批黄瓜因农残超标被封存，均未产生销售记录，召回清单显示“未出库”，"
          "说明拦截发生在出库之前。")
shot(doc, "截图5_查询10召回.png", "图 5-5　查询 10 运行结果：不合格批次召回清单",
     width=15.4, hint="[待插入截图] 请截查询 10 结果（3 行：批次号/产品/基地/检测项目/检测值/标准/状态/已售客户）")

body(doc, "除上述四条，Q2 的 JSON 输出可直接作为开放接口的响应体；Q5、Q6 用窗口函数完成“批次内首末环节损耗率”"
          "与“客户销售额排名”，避免了自连接写法；Q7、Q8 落到 v_base_output_stats 与质检明细上，"
          "供后台看板直接取数。各条 SQL 与完整结果见 05_queries.sql 与附录 A。")

h2(doc, "5.10 运行与验证")
body(doc, "全部脚本已在 MySQL 9.2 实例上按 01→07 的顺序从零执行（建库建表 → 函数视图 → 触发器过程 → "
          "模拟数据 → 查询与事务 → 账号权限 → 事件调度），结果如下表。")
table(doc,
      ["编号", "验证项", "预期结果", "实际结果"],
      [["T1", "建库建表与对象创建", "全部成功",
        "10 张表、5 个视图、3 个触发器、3 个存储过程、2 个函数、2 个事件、10 个索引均创建成功"],
       ["T2", "导入模拟数据", "每表不少于 50 条",
        "基地 56、物料 56、客户 56、批次 60、种植 366、加工 121、质检 120、销售 77、区块 167、用户 60"],
       ["T3", "批次状态自动流转", "合格→已入库，售完→已售罄，不合格→已封存",
        "批次 1 由“待质检”→“已入库”→“已售罄”；批次 2、6 出现不合格项后立即变“已封存”"],
       ["T4", "按批次号溯源", "输出完整时间轴",
        "批次 1 共 15 条：种植 6、加工 3、质检 3、销售 3，日期顺序正确"],
       ["T5", "安全间隔期核查", "识别风险批次",
        "批次 2、6 采收前 7 天施药（毒死蜱安全间隔期 21 天），判定“风险：间隔不足”"],
       ["T6", "销售已封存批次", "被拒绝",
        "ERROR 1644：销售失败：批次已封存（质检不合格或被召回）"],
       ["T7", "超量销售", "被拒绝",
        "ERROR 1644：销售失败：累计销量已超过该批次实际产量"],
       ["T8", "收获日期早于种植日期", "被拒绝",
        "ERROR 3819：Check constraint 'ck_batch_date' is violated"],
       ["T9", "存储过程建批", "返回唯一批次号",
        "返回 B20260801-HN-0002-01（事务演示后回滚，库中批次数仍为 60）"],
       ["T10", "事务回滚", "建批与农事记录同生共死",
        "事务内可见新批次与 1 条农事记录，ROLLBACK 后批次数回到 60"],
       ["T11", "链式存证", "哈希串联",
        "167 个区块按 block_index 递增，每块 prev_hash 等于前块 data_hash"]],
      cap="表 5-4　功能与约束验证结果",
      widths=[1.3, 4.0, 4.6, 7.8], align="left", font_size=9)

body(doc, "拦截效果最能说明“规则下沉到数据库”的价值：对已封存批次执行插入，数据库直接报错并回滚，"
          "应用层即使漏写校验也无法把不合格产品卖出去。")
shot(doc, "截图6_触发器拦截.png", "图 5-6　触发器拦截：向已封存批次插入销售记录被数据库拒绝",
     width=15.4, hint="[待插入截图] 请截 INSERT 到 sales_record 的报错信息（ERROR 1644 销售失败：批次已封存）")

body(doc, "事务部分演示了“建批 + 登记首条农事”的原子性：事务内两条写入都可见，ROLLBACK 之后全部消失，"
          "批次数回到 60，说明存储过程没有偷偷提交事务，边界完全由调用方掌握。")
shot(doc, "截图7_事务回滚.png", "图 5-7　事务演示：回滚后批次数仍为 60",
     width=15.4, hint="[待插入截图] 请截 05_queries.sql 中“事务内批次号/农事记录数”与“批次数（回滚后）=60”的结果")

body(doc, "一致性方面，05_queries.sql 的巡检查询分别检查“有销售却没有质检记录”“已采收却没有加工记录”"
          "“种植中却超过预计收获日期 30 天以上”。前两只在示例数据上返回空结果集，说明质检与加工环节没有漏记；"
          "第三只列出 10 个超期批次，与 ev_overdue_batch_warn 的预警口径一致，可交给后台催办。")
body(doc, "对消费端而言，一次溯源只需一次调用：CALL sp_trace_batch('批次号') 按顺序返回 5 个结果集"
          "（批次主档、种植、加工、质检、销售），前端一一映射到五个折叠面板即可，不必在应用层遍历明细表再拼装。")

doc.add_page_break()

# -----------------------------------------------------------------------------
# 六、与现有系统的衔接
# -----------------------------------------------------------------------------
doc.add_page_break()

# -----------------------------------------------------------------------------
# 七、总结
# -----------------------------------------------------------------------------
h1(doc, "六、总结与不足")

h2(doc, "6.1 完成情况")
body(doc, "本次设计按数据库设计的六个步骤完整走了一遍：需求分析梳理溯源链条上的 9 个实体与 8 组 1 : N 联系，"
          "绘制顶层与 0 层数据流图；概念结构设计给出 9 幅局部 E-R 图与以“产品批次”为枢纽的全局 E-R 图；"
          "逻辑结构设计完成 E-R 到关系模式的转换、函数依赖分析与 1NF/2NF/3NF/BCNF 判定；"
          "物理设计完成建库建表、约束与索引、视图、触发器、存储过程、函数与事件；"
          "数据处理部分导入每表不少于 50 条的模拟数据，并编写 10 条典型查询、事务控制与拦截验证。")
body(doc, "与题目要求逐条对照：数据流图 2 幅（要求 ≥1）；各实体局部 E-R 图与全局 E-R 图齐备，且以批次为核心；"
          "关系模式 9 个（要求 ≥6）并逐条说明范式级别，另以表格列出全部关系表；建库建表 SQL 完整，"
          "题目建议的 6 张表（production_base、product_batch、planting_record、processing_record、"
          "quality_inspection、sales_record）全部实现，另补充 material、customer、trace_block、users 四张表；"
          "查询 10 条、视图 5 个、存储过程 3 个、函数 2 个、触发器 3 个、索引 10 个、事件 2 个，均达到要求下限；"
          "数据规模为基地 56、物料 56、客户 56、批次 60、种植 366、加工 121、质检 120、销售 77、区块 167、用户 60。")
body(doc, "全部对象在 MySQL 9.2 上从零执行验证通过，并用“销售已封存批次被拒绝”“超量销售被拒绝”"
          "“建批事务回滚”等反例证明了数据库层面的规则拦截确实生效——这也是本次设计最实在的收获："
          "约束写在库里，比写在表单里可靠。")

h2(doc, "6.2 不足与后续改进")
body(doc, "① 质检判定字段存在受控冗余（4.4.1 节已说明），若要彻底满足 BCNF，需引入标准表与数值型检测值，"
          "用视图生成判定，这会增加录入复杂度，需要在“规范”和“可用”之间再权衡。")
body(doc, "② 物流运输环节尚未实体化。本次聚焦题目要求的五个节点，未纳入车辆、司机、温度等运输信息，"
          "后续可按同一模式增加 transport_record(batch_id, vehicle_no, driver, depart_time, arrive_time, temperature)。")
body(doc, "③ 链式存证属于“可验证的防篡改”，并非真正分布式共识；若接入联盟链，"
          "只需把 sp_append_block 替换为链节点 SDK 调用，表结构不必改动。")
body(doc, "④ 模拟数据为脚本按规则生成，覆盖了主要业务分支，但缺少真实产区的地块级数据；"
          "查询性能只做了单批次溯源的点查验证，未做并发压测。")

doc.add_page_break()

# -----------------------------------------------------------------------------
# 附录 A
# -----------------------------------------------------------------------------
h1(doc, "附录 A　数据库脚本清单与执行步骤")
body(doc, "全部脚本位于 docs/数据库课程设计/sql/ 目录，需按编号顺序执行；脚本使用 UTF-8 编码，"
          "已在 MySQL 9.2 验证，兼容 MySQL 8.0.16 及以上版本（依赖 CHECK 约束与生成列）。")
table(doc,
      ["序号", "文件名", "内容"],
      [["01", "01_agri_trace_schema.sql", "建库、10 张表、主外键、唯一键、CHECK 约束、索引"],
       ["02", "02_functions_views.sql", "2 个函数 + 5 个视图"],
       ["03", "03_triggers_procedures.sql", "3 个触发器 + 3 个存储过程"],
       ["04", "04_seed_data.sql", "模拟数据：10 张表共 1100 余条（基地 56 / 批次 60 / 种植 366 …）"],
       ["05", "05_queries.sql", "10 条典型查询、存储过程调用、事务回滚与拦截验证"],
       ["06", "06_security_backup.sql", "账号权限、备份与运维说明"],
       ["07", "07_events.sql", "2 个事件（超期预警、不合格批次封存兜底）"]],
      cap="表 A-1　脚本清单",
      widths=[1.4, 6.4, 8.0], align="left")

body(doc, "执行步骤（Windows 命令行，Linux/macOS 把路径换成对应写法即可）：")
code(doc, '''# 1. 进入脚本目录
cd D:\\农溯项目运行代码\\agri-trace_-blockchain\\docs\\数据库课程设计\\sql

# 2. 依次执行（会提示输入 root 口令）
mysql -uroot -p --default-character-set=utf8mb4 < 01_agri_trace_schema.sql
mysql -uroot -p --default-character-set=utf8mb4 < 02_functions_views.sql
mysql -uroot -p --default-character-set=utf8mb4 < 03_triggers_procedures.sql
mysql -uroot -p --default-character-set=utf8mb4 < 04_seed_data.sql
mysql -uroot -p --default-character-set=utf8mb4 < 07_events.sql
mysql -uroot -p --default-character-set=utf8mb4 < 05_queries.sql

# 3. 可选：创建应用账号与报表账号（需要 CREATE USER 权限）
mysql -uroot -p --default-character-set=utf8mb4 < 06_security_backup.sql

# 4. 验证
mysql -uroot -p -e "USE agri_trace; SELECT * FROM v_batch_overview;"

# 5. 重新生成插图（可选，需要 matplotlib）
python ..\\生成图表.py''')

body(doc, "说明：01 号脚本开头包含 DROP DATABASE IF EXISTS agri_trace，重复执行会清空本库数据，"
          "在已有生产数据的实例上执行前务必先备份。")

# -----------------------------------------------------------------------------
# 附录 B 数据字典（由 information_schema 导出的实际结构生成）
# -----------------------------------------------------------------------------
h1(doc, "附录 B　数据字典")
body(doc, "以下字段信息取自 information_schema.COLUMNS，与实际建表结果一致。")

TABLE_CN = {
    "production_base": "生产基地表",
    "material": "农资物料表",
    "product_batch": "产品批次表（核心）",
    "planting_record": "种植记录表",
    "processing_record": "加工记录表",
    "quality_inspection": "质检报告表",
    "customer": "客户表",
    "sales_record": "销售记录表",
    "trace_block": "溯源存证表",
    "users": "系统用户表（沿用）",
}
TABLE_ORDER = list(TABLE_CN.keys())


def load_dict():
    path = os.path.join(os.environ.get("TEMP", "/tmp"), "dict.tsv")
    rows = {}
    with open(path, "r", encoding="utf-8-sig") as f:
        lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    for ln in lines[1:]:
        parts = ln.split("\t")
        if len(parts) < 8:
            continue
        t, c, ctype, nullable, key, default, extra, comment = parts[:8]
        rows.setdefault(t, []).append((c, ctype, nullable, key, default, extra, comment))
    return rows


try:
    dict_rows = load_dict()
except Exception as exc:  # pragma: no cover
    dict_rows = {}
    print("读取数据字典失败：", exc)

for tname in TABLE_ORDER:
    cols = dict_rows.get(tname, [])
    if not cols:
        continue
    h3(doc, "B.{}　{}（{}）".format(TABLE_ORDER.index(tname) + 1, TABLE_CN[tname], tname))
    rows = []
    for (c, ctype, nullable, key, default, extra, comment) in cols:
        key_cn = {"PRI": "PK", "UNI": "UK", "MUL": "IDX"}.get(key, "")
        if extra and "auto_increment" in extra:
            key_cn = (key_cn + " 自增").strip()
        elif extra and "STORED GENERATED" in extra:
            key_cn = (key_cn + " 生成列").strip()
        rows.append([c, ctype, "是" if nullable == "YES" else "否", key_cn or "—",
                     default or "—", comment])
    table(doc, ["字段名", "类型", "可空", "键", "默认值", "说明"], rows,
          widths=[3.5, 4.2, 1.0, 1.7, 2.4, 2.4], font_size=8.2, align="left")

# -----------------------------------------------------------------------------
# 结尾
# -----------------------------------------------------------------------------
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("（全文完）")
set_font(r, SONG, 10.5, color="808080")

page_number_footer(doc.sections[0])
doc.save(OUT)
print("报告已生成：", OUT)