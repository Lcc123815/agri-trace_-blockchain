# -*- coding: utf-8 -*-
"""
生成农产品溯源管理系统课程设计所需的全部插图。

设计原则：画布坐标单位 = 厘米，figsize 直接等于“最终打印尺寸”，
因此图中字号就是打印出来的实际字号，嵌进 Word 后不会被缩小到看不清。

    图1  顶层数据流图      15.2 × 8.3 cm
    图2  0 层数据流图      15.2 × 16.6 cm
    图3  各实体局部 E-R 图  15.2 × 18.6 cm
    图4  全局 E-R 图       15.2 × 10.0 cm

运行：python 生成图表.py
依赖：matplotlib
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon,
                               Rectangle)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "图")
os.makedirs(OUT_DIR, exist_ok=True)

C_ENTITY_FILL, C_ENTITY_EDGE = "#EAF2FB", "#2F6FB5"
C_PROC_FILL, C_PROC_EDGE = "#FDF1E3", "#C97B1E"
C_STORE_FILL, C_STORE_EDGE = "#EDF6EC", "#4B7F52"
C_CORE_FILL, C_CORE_EDGE = "#FDECEC", "#B03A48"
C_LINE = "#4A4A4A"
C_FLOW = "#2F6FB5"
C_BUS = "#C97B1E"
C_READ = "#7A5AA6"


def new_canvas(w_cm, h_cm, dpi=300, ylim=None):
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_cm)
    ax.set_ylim(0, h_cm) if ylim is None else ax.set_ylim(*ylim)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def rbox(ax, x, y, w, h, text, fill, edge, fs=7.0, bold=True, lw=0.9, ls="-",
         z=3, color="#1A1A1A", rounding=0.08):
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        facecolor=fill, edgecolor=edge, linewidth=lw, linestyle=ls, zorder=z))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=color, zorder=z + 1,
            linespacing=1.35)


def store_box(ax, x, y, w, h, code, name, fill=C_STORE_FILL, edge=C_STORE_EDGE, fs=5.6):
    """数据存储：左侧编号格 + 右侧名称，右边开口"""
    x0, y0 = x - w / 2, y - h / 2
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor=fill, edgecolor="none", zorder=2))
    ax.plot([x0, x0 + w, x0 + w], [y0 + h, y0 + h, y0], color=edge, lw=1.0, zorder=3)
    ax.plot([x0, x0 + w], [y0, y0], color=edge, lw=1.0, zorder=3)
    ax.plot([x0, x0], [y0, y0 + h], color=edge, lw=1.0, zorder=3)
    ax.plot([x0 + 0.6, x0 + 0.6], [y0, y0 + h], color=edge, lw=0.7, zorder=3)
    ax.text(x0 + 0.3, y, code, ha="center", va="center", fontsize=fs - 0.2,
            fontweight="bold", color=edge, zorder=4)
    ax.text(x0 + 0.68, y, name, ha="left", va="center", fontsize=fs, color="#222", zorder=4)


def arrow(ax, p1, p2, color=C_LINE, lw=0.7, ls="-", z=5):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=5.5,
                                 color=color, lw=lw, linestyle=ls, shrinkA=0,
                                 shrinkB=0, zorder=z))


def poly_arrow(ax, points, color=C_LINE, lw=0.7, ls="-", head=True, z=5):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if head:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=z,
                solid_capstyle="round")
        ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>",
                                     mutation_scale=5.5, color=color, lw=lw,
                                     linestyle=ls, zorder=z))
    else:
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="round")


def flow_label(ax, x, y, text, fs=5.4, color=C_FLOW, ha="center", va="bottom"):
    ax.text(x, y, text, ha=ha, va=va, fontsize=fs, color=color, zorder=6,
            linespacing=1.25,
            bbox=dict(boxstyle="round,pad=0.06", fc="white", ec="none", alpha=0.95))


# =============================================================================
# 图1  顶层数据流图
# =============================================================================
def draw_top_dfd():
    W, H = 15.2, 8.3
    fig, ax = new_canvas(W, H)

    # 中心加工
    cx, cy, pw, ph = 7.6, 4.15, 4.3, 5.3
    rbox(ax, cx, cy, pw, ph, "", C_PROC_FILL, C_PROC_EDGE, fs=7, lw=1.2)
    ax.text(cx, cy + 1.1, "0", ha="center", va="center", fontsize=8.5, color="#8A5A1E", zorder=5)
    ax.text(cx, cy - 0.35, "农产品溯源\n管理系统", ha="center", va="center", fontsize=9.5,
            fontweight="bold", zorder=5, linespacing=1.5)

    rows = [6.5, 4.15, 1.8]
    left = ["农户／生产基地", "加工企业", "质检机构"]
    right = ["经销商／客户", "消费者", "系统管理员"]
    flows_left = [("基地备案、批次计划\n农事操作记录", "批次号与二维码\n农事提醒"),
                  ("加工环节与\n投料记录", "待加工批次通知"),
                  ("检测项目与\n判定结果", "送检批次清单")]
    flows_right = [("销售出库单", "出库校验结果"),
                   ("按批次号\n发起查询", "全链路溯源报告"),
                   ("物料、客户\n等主数据", "统计报表、\n召回预警")]

    ew, eh, ex, rx = 3.0, 1.0, 1.7, 13.5
    for i, y in enumerate(rows):
        rbox(ax, ex, y, ew, eh, left[i], C_ENTITY_FILL, C_ENTITY_EDGE, fs=6.8)
        rbox(ax, rx, y, ew, eh, right[i], C_ENTITY_FILL, C_ENTITY_EDGE, fs=6.8)

        # 左：实体 → 系统，系统 → 实体
        arrow(ax, (ex + ew / 2, y + 0.16), (cx - pw / 2, y + 0.16), color=C_FLOW)
        arrow(ax, (cx - pw / 2, y - 0.16), (ex + ew / 2, y - 0.16), color=C_FLOW)
        flow_label(ax, 4.35, y + 0.3, flows_left[i][0], fs=5.0)
        flow_label(ax, 4.35, y - 0.3, flows_left[i][1], fs=5.0, va="top")

        # 右：实体 → 系统，系统 → 实体
        arrow(ax, (rx - ew / 2, y + 0.16), (cx + pw / 2, y + 0.16), color=C_FLOW)
        arrow(ax, (cx + pw / 2, y - 0.16), (rx - ew / 2, y - 0.16), color=C_FLOW)
        flow_label(ax, 10.55, y + 0.3, flows_right[i][1], fs=5.0)
        flow_label(ax, 10.55, y - 0.3, flows_right[i][0], fs=5.0, va="top")

    fig.savefig(os.path.join(OUT_DIR, "图1_顶层数据流图.png"), facecolor="white")
    plt.close(fig)


# =============================================================================
# 图2  0 层数据流图
# =============================================================================
def draw_level0_dfd():
    W, H = 15.2, 15.0
    fig, ax = new_canvas(W, H, ylim=(1.1, 16.1))

    rows = [13.9, 11.5, 9.1, 6.7, 4.3]
    store_x, store_w = 9.0, 3.4
    proc_x, proc_w = 5.4, 2.6
    ent_x, ent_w, ent_h = 1.35, 2.3, 1.0

    # ---- 数据存储 ----
    store_box(ax, store_x, 15.6, 3.4, 0.78, "D2", "产品批次（核心）", C_CORE_FILL, C_CORE_EDGE, fs=6.0)
    for y, code, name in [(13.9, "D1", "生产基地"), (11.5, "D3", "种植记录"),
                          (9.1, "D4", "加工记录"), (6.7, "D5", "质检报告"),
                          (4.3, "D6", "销售记录"), (2.6, "D7", "客户档案")]:
        store_box(ax, store_x, y, 3.4, 0.74, code, name, fs=5.8)

    # ---- 加工 ----
    for y, text in zip(rows, ["1\n基地与批次建档", "2\n种植过程记录", "3\n加工记录登记",
                              "4\n质量检验管理", "5\n销售出库登记"]):
        rbox(ax, proc_x, y, proc_w, 1.05, text, C_PROC_FILL, C_PROC_EDGE, fs=5.9, lw=0.9)
    rbox(ax, 13.55, 7.3, 2.5, 1.5, "6\n溯源查询\n与统计", C_PROC_FILL, C_PROC_EDGE, fs=5.9, lw=0.9)

    # ---- 外部实体 ----
    rbox(ax, ent_x, 12.7, ent_w, 3.1, "农户／\n生产基地", C_ENTITY_FILL, C_ENTITY_EDGE, fs=6.2)
    for y, name in [(8.0, "加工企业"), (5.5, "质检机构"), (3.0, "经销商／\n客户")]:
        rbox(ax, ent_x, y, ent_w, 1.0, name, C_ENTITY_FILL, C_ENTITY_EDGE, fs=6.2)
    rbox(ax, 13.55, 11.0, ent_w, 1.0, "消费者", C_ENTITY_FILL, C_ENTITY_EDGE, fs=6.2)
    rbox(ax, 13.55, 3.4, ent_w, 1.0, "系统管理员", C_ENTITY_FILL, C_ENTITY_EDGE, fs=6.2)

    # ---- 实体 → 加工 成对箭头 ----
    def pair(y, out_label, back_label):
        arrow(ax, (ent_x + ent_w / 2, y + 0.14), (proc_x - proc_w / 2, y + 0.14), color=C_FLOW)
        arrow(ax, (proc_x - proc_w / 2, y - 0.14), (ent_x + ent_w / 2, y - 0.14), color=C_FLOW)
        flow_label(ax, 3.05, y + 0.26, out_label, fs=5.0)
        flow_label(ax, 3.05, y - 0.26, back_label, fs=5.0, va="top")

    pair(13.9, "基地与批次信息", "批次号＋二维码")
    pair(11.5, "农事操作记录", "农事提醒")
    pair(9.1, "加工与投料", "待加工通知")
    pair(6.7, "检测结果", "送检清单")
    pair(4.3, "出库单", "校验结果")

    # 消费者 / 管理员
    arrow(ax, (13.1, 10.5), (13.1, 8.1), color=C_FLOW)
    flow_label(ax, 13.05, 9.4, "溯源查询", fs=5.0, ha="right", va="center")
    arrow(ax, (14.0, 8.1), (14.0, 10.5), color=C_FLOW)
    flow_label(ax, 14.05, 9.4, "溯源报告", fs=5.0, ha="left", va="center")
    arrow(ax, (13.1, 3.9), (13.1, 6.5), color=C_FLOW)
    flow_label(ax, 13.05, 5.3, "统计需求", fs=5.0, ha="right", va="center")
    arrow(ax, (14.0, 6.5), (14.0, 3.9), color=C_FLOW)
    flow_label(ax, 14.05, 5.3, "报表/预警", fs=5.0, ha="left", va="center")

    # ---- 加工 → 自有存储 ----
    for y in rows:
        arrow(ax, (proc_x + proc_w / 2, y), (store_x - store_w / 2 - 0.02, y), color=C_LINE)
    # P5 另写一份客户档案 D7
    poly_arrow(ax, [(proc_x, 3.775), (proc_x, 2.6),
                    (store_x - store_w / 2 - 0.02, 2.6)], color=C_LINE)

    # ---- 批次状态回写总线（写入 D2） ----
    bus_x, bus_top = 7.0, 15.6
    ax.plot([bus_x, bus_x], [rows[-1], rows[0]], color=C_BUS, lw=1.1, ls="--", zorder=4)
    for y in rows:
        ax.plot([proc_x + proc_w / 2, bus_x], [y, y], color=C_BUS, lw=1.1, ls="--", zorder=4)
    poly_arrow(ax, [(bus_x, rows[0]), (bus_x, bus_top), (store_x - store_w / 2 - 0.02, bus_top)],
               color=C_BUS, ls="--", lw=1.1)
    ax.text(7.12, 14.68, "各环节回写\n批次状态", fontsize=4.6, color=C_BUS,
            ha="left", va="center", linespacing=1.3, zorder=6)

    # ---- 溯源查询：只读读取 D1—D7 ----
    read_x = 11.35
    for y in [15.6] + rows + [2.6]:
        ax.plot([store_x + store_w / 2, read_x], [y, y], color=C_READ, lw=0.6, ls=":", zorder=4)
    ax.plot([read_x, read_x], [2.6, 15.6], color=C_READ, lw=0.8, ls=":", zorder=4)
    poly_arrow(ax, [(read_x, 7.3), (13.55 - 1.25, 7.3)], color=C_READ, ls=":", lw=0.8)
    ax.text(11.45, 8.6, "只读\n读取", fontsize=4.9, color=C_READ, ha="left", va="center",
            linespacing=1.3, zorder=6)

    fig.savefig(os.path.join(OUT_DIR, "图2_0层数据流图.png"), facecolor="white")
    plt.close(fig)


# =============================================================================
# 图3  各实体局部 E-R 图（属性用中文名，英文字段见正文表格）
# =============================================================================
ENTITIES = [
    ("生产基地", "production_base",
     [("基地编号 PK", "pk"), ("基地编码", ""), ("基地名称", ""), ("地址", ""),
      ("联系人", ""), ("联系电话", ""), ("面积(亩)", ""), ("认证编号", ""), ("建档时间", "")]),
    ("农资物料", "material",
     [("物料编号 PK", "pk"), ("物料名称", ""), ("物料类别", ""), ("品牌", ""),
      ("登记证号", ""), ("计量单位", ""), ("安全间隔期", "")]),
    ("产品批次", "product_batch",
     [("批次编号 PK", "pk"), ("批次号", ""), ("产品名称", ""), ("产品类别", ""),
      ("基地编号 FK", "fk"), ("种植开始日期", ""), ("预计收获日期", ""), ("实际采收日期", ""),
      ("计划产量", ""), ("实际产量", ""), ("批次状态", ""), ("溯源二维码", "")]),
    ("种植记录", "planting_record",
     [("记录编号 PK", "pk"), ("批次编号 FK", "fk"), ("农事类型", ""), ("操作日期", ""),
      ("物料编号 FK", "fk"), ("用量", ""), ("操作员", ""), ("天气", ""), ("备注", "")]),
    ("加工记录", "processing_record",
     [("加工编号 PK", "pk"), ("批次编号 FK", "fk"), ("加工环节", ""), ("加工时间", ""),
      ("加工厂", ""), ("投入量", ""), ("产出量", ""), ("负责人", ""), ("备注", "")]),
    ("质检报告", "quality_inspection",
     [("明细编号 PK", "pk"), ("报告编号", ""), ("批次编号 FK", "fk"), ("检测项目", ""),
      ("检测值", ""), ("标准限值", ""), ("判定结论", ""), ("检测机构", ""), ("检测员", ""),
      ("检测日期", ""), ("报告附件", "")]),
    ("客户", "customer",
     [("客户编号 PK", "pk"), ("客户名称", ""), ("客户类型", ""), ("联系人", ""),
      ("联系电话", ""), ("地址", ""), ("信用等级", "")]),
    ("销售记录", "sales_record",
     [("销售编号 PK", "pk"), ("批次编号 FK", "fk"), ("客户编号 FK", "fk"), ("销售日期", ""),
      ("数量", ""), ("单价", ""), ("渠道", ""), ("单据号", ""), ("经办人", "")]),
    ("溯源存证", "trace_block",
     [("区块编号 PK", "pk"), ("区块高度", ""), ("批次编号 FK", "fk"), ("环节类型", ""),
      ("数据快照", ""), ("前块哈希", ""), ("本块哈希", ""), ("生成时间", "")]),
]


def _slots(cx, cy, n):
    """属性椭圆布点：上排 3、下排 3、左侧、右侧"""
    top = min(n, 3)
    bottom = min(n - top, 3)
    rest = n - top - bottom
    left = (rest + 1) // 2
    right = rest - left
    slots = []
    xs = [cx - 1.52, cx, cx + 1.52]
    for i in range(top):
        slots.append((xs[i], cy + 1.40))
    for i in range(bottom):
        slots.append((xs[i], cy - 1.40))
    ys_left = [cy + 0.62 - i * 0.62 for i in range(left)]
    for i in range(left):
        slots.append((cx - 1.74, ys_left[i]))
    ys_right = [cy + 0.62 - i * 0.62 for i in range(right)]
    for i in range(right):
        slots.append((cx + 1.74, ys_right[i]))
    return slots


def draw_entity_cell(ax, cx, cy, cn, en, attrs, core=False):
    fill, edge = (C_CORE_FILL, C_CORE_EDGE) if core else ("#FFFFFF", "#3A3A3A")
    ew, eh = 1.85, 0.82
    items = attrs

    ax.text(cx, cy + 2.32, f"{cn}", ha="center", va="center", fontsize=6.4,
            fontweight="bold", color="#B03A48" if core else "#1F3864")
    ax.text(cx, cy + 2.05, en, ha="center", va="center", fontsize=4.8, color="#777")

    for (ax_, ay_), (label, kind) in zip(_slots(cx, cy, len(items)), items):
        # 连接线：从实体框边缘指向椭圆
        sx = max(min(ax_, cx + ew / 2 - 0.05), cx - ew / 2 + 0.05)
        sy = max(min(ay_, cy + eh / 2 - 0.05), cy - eh / 2 + 0.05)
        if abs(ay_ - cy) > eh / 2:
            sx = cx if abs(ax_ - cx) < 0.2 else ax_
        ax.plot([sx, ax_], [sy, ay_], color="#B5B5B5", lw=0.4, zorder=1)

        fcolor = "#FBEDEE" if kind else "#FFFFFF"
        ecolor = "#B03A48" if kind else "#8C8C8C"
        ax.add_patch(Ellipse((ax_, ay_), 1.38, 0.44, facecolor=fcolor, edgecolor=ecolor,
                             lw=0.55, zorder=3))
        ax.text(ax_, ay_, label, ha="center", va="center", fontsize=5.0,
                color="#8B2635" if kind else "#222", zorder=4,
                fontweight="bold" if kind else "normal")

    ax.add_patch(Rectangle((cx - ew / 2, cy - eh / 2), ew, eh, facecolor=fill,
                           edgecolor=edge, lw=1.1 if core else 0.9, zorder=3))
    ax.text(cx, cy, cn, ha="center", va="center", fontsize=6.2, fontweight="bold", zorder=4)


def draw_entity_diagrams():
    cols, rows = 3, 3
    pad = 0.45
    cw = (15.2 - 2 * pad) / cols
    ch = 5.0
    W, H = 15.2, rows * ch
    fig, ax = new_canvas(W, H)

    for idx, (cn, en, attrs) in enumerate(ENTITIES):
        r, c = divmod(idx, cols)
        cx = pad + c * cw + cw / 2
        cy = H - r * ch - ch / 2 - 0.1
        draw_entity_cell(ax, cx, cy, cn, en, attrs, core=(cn == "产品批次"))
        if c < cols - 1:
            ax.plot([cx + cw / 2 - 0.02, cx + cw / 2 - 0.02], [cy - ch / 2 + 0.12, cy + ch / 2 - 0.12],
                    color="#EDEDED", lw=0.4, zorder=0)
        if r < rows - 1:
            ax.plot([cx - cw / 2 + 0.12, cx + cw / 2 - 0.12], [cy - ch / 2, cy - ch / 2],
                    color="#EDEDED", lw=0.4, zorder=0)

    fig.savefig(os.path.join(OUT_DIR, "图3_各实体E-R图.png"), facecolor="white")
    plt.close(fig)


# =============================================================================
# 图4  全局 E-R 图
# =============================================================================
def diamond(ax, x, y, w, h, text, fs=5.2):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FBEFEF", edgecolor="#B03A48",
                         lw=0.8, zorder=4))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color="#8B2635", zorder=5)


def ent_box(ax, x, y, w, h, name, en, core=False):
    fill, edge = (C_CORE_FILL, C_CORE_EDGE) if core else ("#FFFFFF", C_ENTITY_EDGE)
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.06",
                                facecolor=fill, edgecolor=edge, lw=1.2 if core else 0.8, zorder=4))
    ax.text(x, y + 0.16, name, ha="center", va="center", fontsize=6.2, fontweight="bold",
            color="#1A1A1A", zorder=5)
    ax.text(x, y - 0.16, en, ha="center", va="center", fontsize=4.5, color="#777", zorder=5)


def draw_global_er():
    W, H = 15.2, 10.0
    fig, ax = new_canvas(W, H)

    pos = {
        "base": (2.95, 8.55),
        "block": (7.7, 8.95),
        "batch": (7.5, 5.45),
        "material": (1.45, 4.7),
        "planting": (2.3, 1.95),
        "processing": (5.5, 1.05),
        "quality": (8.5, 0.95),
        "sales": (12.2, 2.15),
        "customer": (13.35, 5.35),
    }
    size = {k: (2.5, 0.78) for k in pos}

    rel = {
        "拥有": (5.25, 7.1),
        "存证": (7.75, 7.35),
        "记录": (4.1, 3.95),
        "使用": (1.6, 3.35),
        "加工": (5.75, 3.45),
        "检验": (8.4, 3.35),
        "销售": (10.2, 3.95),
        "购买": (13.0, 3.9),
    }

    links = [
        ("base", "拥有", "1", None), ("batch", "拥有", "N", None),
        ("block", "存证", "N", None), ("batch", "存证", "1", None),
        ("batch", "记录", "1", (6.07, 4.82)), ("planting", "记录", "N", None),
        ("material", "使用", "1", None), ("planting", "使用", "N", None),
        ("batch", "加工", "1", (6.51, 4.32)), ("processing", "加工", "N", None),
        ("batch", "检验", "1", (7.96, 4.38)), ("quality", "检验", "N", None),
        ("batch", "销售", "1", (8.72, 4.78)), ("sales", "销售", "N", None),
        ("customer", "购买", "1", None), ("sales", "购买", "N", None),
    ]

    for a, r, card, fixed in links:
        x1, y1 = pos[a]
        x2, y2 = rel[r]
        ax.plot([x1, x2], [y1, y2], color="#6B6B6B", lw=0.7, zorder=2)
        dx, dy = x2 - x1, y2 - y1
        dist = max((dx ** 2 + dy ** 2) ** 0.5, 1e-6)
        ux, uy = dx / dist, dy / dist
        hw, hh = size[a][0] / 2, size[a][1] / 2
        r0 = min(hw / abs(ux) if abs(ux) > 1e-6 else 9e9,
                 hh / abs(uy) if abs(uy) > 1e-6 else 9e9)
        # 基数标记：默认落在实体框外并沿连线分散；产品批次一侧的四个“1”手工定位，避免扎堆
        d = max(r0 + 0.28, 0.42 * dist)
        lx, ly = fixed if fixed else (x1 + ux * d, y1 + uy * d)
        ax.text(lx, ly, card, fontsize=5.0, fontweight="bold", color="#B03A48",
                ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="circle,pad=0.1", fc="white", ec="#E9C6C9", lw=0.4))

    for name, (x, y) in rel.items():
        diamond(ax, x, y, 1.15, 0.62, name)

    ent_box(ax, *pos["base"], *size["base"], "生产基地", "production_base")
    ent_box(ax, *pos["block"], *size["block"], "溯源存证", "trace_block")
    ent_box(ax, *pos["batch"], *size["batch"], "产品批次（核心）", "product_batch", core=True)
    ent_box(ax, *pos["material"], *size["material"], "农资物料", "material")
    ent_box(ax, *pos["planting"], *size["planting"], "种植记录", "planting_record")
    ent_box(ax, *pos["processing"], *size["processing"], "加工记录", "processing_record")
    ent_box(ax, *pos["quality"], *size["quality"], "质检报告", "quality_inspection")
    ent_box(ax, *pos["sales"], *size["sales"], "销售记录", "sales_record")
    ent_box(ax, *pos["customer"], *size["customer"], "客户", "customer")

    fig.savefig(os.path.join(OUT_DIR, "图4_全局E-R图.png"), facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    draw_top_dfd()
    draw_level0_dfd()
    draw_entity_diagrams()
    draw_global_er()
    print("图表已生成到：", OUT_DIR)
    for f in sorted(os.listdir(OUT_DIR)):
        print(" -", f)