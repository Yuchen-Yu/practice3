from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager
import streamlit as st


# ============================================================
# 页面设置
# ============================================================

st.set_page_config(
    page_title="超深金刚石形成过程可视化",
    page_icon="💎",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.0rem; padding-bottom: 2rem; max-width: 1500px;}
    [data-testid="stMetricValue"] {font-size: 1.55rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 中文字体：强制验证“真的包含中文字形”，避免 Matplotlib 方框
# ============================================================

def _font_has_chinese(font_path: Path) -> bool:
    """检查字体文件是否真的包含常用汉字“中、文、金、刚、石”字形。"""
    try:
        ft = font_manager.get_font(str(font_path))
        cmap = ft.get_charmap()
        required = "中文金刚石"
        return all(ord(ch) in cmap for ch in required)
    except Exception:
        return False


def _configure_chinese_font():
    """
    优先顺序：
    1. Windows SimHei（用户本机如果安装）
    2. Microsoft YaHei
    3. macOS PingFang
    4. Linux / Streamlit Cloud 的 Noto Sans CJK
    5. WenQuanYi / AR PL 中文字体

    关键点：不是只检查“字体名”，而是检查字体文件是否真的含中文字形。
    """
    candidate_paths = [
        # Windows
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/msyhbd.ttc"),

        # macOS
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/System/Library/Fonts/STHeiti Medium.ttc"),
        Path("/Library/Fonts/Arial Unicode.ttf"),

        # Linux / Streamlit Cloud
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
        Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        Path("/usr/share/fonts/truetype/arphic-gbsn00lp/gbsn00lp.ttf"),
        Path("/usr/share/fonts/truetype/arphic/uming.ttc"),
    ]

    chosen_path = None

    # 第一轮：检查明确路径
    for path in candidate_paths:
        if path.exists() and _font_has_chinese(path):
            chosen_path = path
            break

    # 第二轮：扫描 Matplotlib 已知字体，找真正包含中文字形的字体
    if chosen_path is None:
        preferred_names = [
            "SimHei",
            "Microsoft YaHei",
            "PingFang SC",
            "Noto Sans CJK SC",
            "Noto Sans CJK JP",
            "WenQuanYi Zen Hei",
            "AR PL SungtiL GB",
            "AR PL UMing CN",
        ]
        for family in preferred_names:
            for entry in font_manager.fontManager.ttflist:
                if entry.name == family:
                    p = Path(entry.fname)
                    if p.exists() and _font_has_chinese(p):
                        chosen_path = p
                        break
            if chosen_path is not None:
                break

    if chosen_path is None:
        raise RuntimeError(
            "没有找到支持中文的 Matplotlib 字体。"
            "Streamlit Cloud 请在仓库根目录加入 packages.txt，内容为 fonts-noto-cjk。"
        )

    # 强制注册，不依赖 Matplotlib 的旧字体缓存。
    try:
        font_manager.fontManager.addfont(str(chosen_path))
    except Exception:
        pass

    prop = font_manager.FontProperties(fname=str(chosen_path))
    family_name = prop.get_name()

    # 按用户要求使用 rcParams；SimHei 存在时会优先使用 SimHei。
    mpl.rcParams["font.family"] = "sans-serif"
    mpl.rcParams["font.sans-serif"] = [
        family_name,
        "SimHei",
        "Microsoft YaHei",
        "Noto Sans CJK SC",
        "WenQuanYi Zen Hei",
        "AR PL SungtiL GB",
        "DejaVu Sans",
    ]
    mpl.rcParams["axes.unicode_minus"] = False
    mpl.rcParams["figure.dpi"] = 120
    mpl.rcParams["savefig.dpi"] = 160
    mpl.rcParams["axes.facecolor"] = "#FFFFFF"

    return prop, family_name, str(chosen_path)


ZH_FONT_PROP, ZH_FONT, ZH_FONT_PATH = _configure_chinese_font()

# 所有 Matplotlib 文本的全局排版参数
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": [
            ZH_FONT,
            "SimHei",
            "Microsoft YaHei",
            "Noto Sans CJK SC",
            "WenQuanYi Zen Hei",
            "DejaVu Sans",
        ],
        "axes.unicode_minus": False,
        "font.size": 12,
        "axes.titlesize": 16,
        "axes.labelsize": 13,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "#FFFFFF",
        "axes.linewidth": 1.0,
        "legend.fontsize": 11,
        "figure.dpi": 120,
        "savefig.dpi": 160,
    }
)


# ============================================================
# 科学框架
# ============================================================
# 主过程框架：Nestola et al. (2023), Nature 613, 85–89
# 1. 冷的含水俯冲板片把 H2O 与碳带入过渡带；
# 2. 接近 660 km 时，冷板片底部受到更热下地幔的热输入；
# 3. 含水相失稳并脱水，产生富 H2O 流体；
# 4. 流体向较冷板片内部迁移并发生再水合；
# 5. 水被重新固定后，剩余流体分馏并变得强还原；
# 6. 金刚石成核并持续生长；
# 7. 接近 660 km，ringwoodite -> bridgmanite + ferropericlase；
# 8. 后期金刚石生长捕获不同深部矿物。
#
# 这是 reduced-order teaching model：
# - 不求解 Stokes 流场；
# - 不求解 Darcy 流；
# - 不做 Gibbs 自由能最小化；
# - 不把动画中的时间、粒子速度和相比例解释为天然样品的定量结果。
# ============================================================


# ============================================================
# 配色
# ============================================================

C_SLAB = "#6E9ECD"
C_SLAB_EDGE = "#315F8A"
C_WATER = "#35AFCB"
C_FLUID = "#69D7ED"
C_CARBON = "#303640"
C_DIAMOND = "#F1FBFF"
C_DIAMOND_EDGE = "#459DBF"
C_RING = "#5CA46A"
C_BDM = "#876CAD"
C_FPER = "#D78643"
C_REDUCED = "#344E45"
C_BOUNDARY = "#666F77"
C_TEXT = "#24313D"
C_GOLD = "#C99B2E"
C_HOT = "#C35F42"
C_GREY = "#727D85"


# ============================================================
# 基础函数与降阶动力学
# ============================================================

def clamp(x, a=0.0, b=1.0):
    return np.clip(x, a, b)


def smoothstep(x, a, b):
    arr = np.asarray(x, dtype=float)
    if b <= a:
        y = (arr >= b).astype(float)
    else:
        u = np.clip((arr - a) / (b - a), 0.0, 1.0)
        y = u * u * (3.0 - 2.0 * u)
    return float(y) if np.ndim(y) == 0 else y


def logistic(x, x0, width):
    return 1.0 / (1.0 + np.exp(-(np.asarray(x, dtype=float) - x0) / width))


TOTAL_TIME_MYR = 60.0
SLAB_T0_C = 850.0
LOWER_MANTLE_T_C = 1750.0
THERMAL_TAU_MYR = 17.0
DIAMOND_K_GROWTH = 0.18


STAGE_CN = [
    "冷板片俯冲",
    "660 km附近加热与脱水",
    "流体迁移与再水合",
    "流体分馏与金刚石成核",
    "金刚石生长与包裹体捕获",
    "林伍德石转变为布里奇曼石 + 铁方镁石",
]

STAGE_RANGES = [
    (0.00, 0.20),
    (0.20, 0.38),
    (0.38, 0.56),
    (0.56, 0.73),
    (0.73, 0.88),
    (0.88, 1.00),
]


@dataclass(frozen=True)
class State:
    s: float
    time_myr: float
    stage: int
    stage_name: str
    depth: float
    pressure: float
    temperature: float
    heat_transfer: float
    dehydration: float
    rehydration: float
    fluid: float
    reducing: float
    growth: float
    ringwoodite: float
    bridgmanite: float
    ferropericlase: float
    second_dehydration: float


def stage_from_s(s: float):
    for i, (a, b) in enumerate(STAGE_RANGES):
        if s <= b + 1e-12:
            return i, STAGE_CN[i]
    return 5, STAGE_CN[-1]


def pressure_from_depth(z):
    depths = np.array([250, 410, 520, 660, 800], dtype=float)
    pressures = np.array([8.0, 13.5, 17.8, 23.5, 29.0], dtype=float)
    return np.interp(z, depths, pressures)


def _drivers_at_time(t_myr):
    """连续的教学降阶动力学。"""
    t = np.asarray(t_myr, dtype=float)

    # 同一段板片沿规定路径下沉，约前18 Myr到达反应区。
    descent = smoothstep(t, 0.0, 18.0)
    depth = 300.0 + (665.0 - 300.0) * descent

    # 接近660 km后才开启明显热交换。
    heat_contact = smoothstep(depth, 560.0, 650.0)
    dt_heat = np.maximum(t - 12.0, 0.0)
    thermal_relax = 1.0 - np.exp(-dt_heat / THERMAL_TAU_MYR)
    temperature = SLAB_T0_C + (LOWER_MANTLE_T_C - SLAB_T0_C) * thermal_relax * heat_contact

    # 第一次深部脱水。
    dehydration = logistic(temperature, 1120.0, 55.0) * smoothstep(depth, 590.0, 650.0)

    # 迁移一段时间后，水重新被冷区矿物固定。
    rehydration = dehydration * logistic(t, 29.0, 2.8)

    # 后期继续升温产生第二次脱水。
    second_dehyd = logistic(temperature, 1500.0, 45.0) * smoothstep(depth, 640.0, 665.0)

    # 自由流体量：产生 - 再固定 + 后期释放。
    fluid = np.clip(0.05 + 0.72 * dehydration - 0.52 * rehydration + 0.42 * second_dehyd, 0.0, 1.0)

    # 水被再固定后，剩余流体分馏并趋于强还原。
    reducing = np.clip(rehydration * logistic(t, 33.0, 2.8) * (1.0 - 0.15 * second_dehyd), 0.0, 1.0)

    # 660 km附近高温相变。
    phase = np.clip(logistic(temperature, 1510.0, 45.0) * smoothstep(depth, 640.0, 665.0), 0.0, 1.0)

    return depth, temperature, heat_contact, dehydration, rehydration, fluid, reducing, phase, second_dehyd


def _diamond_growth_at_time(t_end_myr: float) -> float:
    """
    连续生长代理：
        dG/dt = k_g * F_fluid * R_red * (1-G)
    """
    if t_end_myr <= 0:
        return 0.0

    grid = np.linspace(0.0, float(t_end_myr), 260)
    _z, _T, _heat, _D, _R, fluid, reducing, _phase, _D2 = _drivers_at_time(grid)

    G = 0.0
    for i in range(1, len(grid)):
        dt = grid[i] - grid[i - 1]
        rate = DIAMOND_K_GROWTH * float(fluid[i]) * float(reducing[i]) * (1.0 - G)
        G = float(np.clip(G + rate * dt, 0.0, 1.0))
    return G


def get_state(s: float) -> State:
    s = float(clamp(s))
    t = s * TOTAL_TIME_MYR
    stage, stage_name = stage_from_s(s)

    z, T, heat, D, R, F, red, phase, D2 = _drivers_at_time(np.array([t]))
    z = float(z[0])
    T = float(T[0])
    heat = float(heat[0])
    D = float(D[0])
    R = float(R[0])
    F = float(F[0])
    red = float(red[0])
    phase = float(phase[0])
    D2 = float(D2[0])

    G = _diamond_growth_at_time(t)

    return State(
        s=s,
        time_myr=t,
        stage=stage,
        stage_name=stage_name,
        depth=z,
        pressure=float(pressure_from_depth(z)),
        temperature=T,
        heat_transfer=heat,
        dehydration=D,
        rehydration=R,
        fluid=F,
        reducing=red,
        growth=G,
        ringwoodite=1.0 - phase,
        bridgmanite=0.68 * phase,
        ferropericlase=0.32 * phase,
        second_dehydration=D2,
    )


# ============================================================
# 几何
# ============================================================

SLAB_CENTER = np.array(
    [
        [1030.0, 0.0],
        [920.0, 95.0],
        [770.0, 225.0],
        [640.0, 365.0],
        [555.0, 505.0],
        [510.0, 660.0],
        [535.0, 790.0],
    ]
)


def polyline_point(points, t):
    seg = np.diff(points, axis=0)
    lengths = np.sqrt(np.sum(seg**2, axis=1))
    cum = np.r_[0.0, np.cumsum(lengths)]
    target = clamp(t) * cum[-1]
    j = np.searchsorted(cum, target, side="right") - 1
    j = int(np.clip(j, 0, len(seg) - 1))
    local = (target - cum[j]) / max(lengths[j], 1e-9)
    return points[j] + local * seg[j]


def slab_polygon(points, half_width=42.0):
    points = np.asarray(points, float)
    tang = np.zeros_like(points)
    tang[1:-1] = points[2:] - points[:-2]
    tang[0] = points[1] - points[0]
    tang[-1] = points[-1] - points[-2]
    tang /= np.maximum(np.sqrt(np.sum(tang**2, axis=1, keepdims=True)), 1e-9)
    normal = np.c_[-tang[:, 1], tang[:, 0]]
    return np.vstack([points + half_width * normal, (points - half_width * normal)[::-1]])


def diamond_vertices(cx, cy, r):
    ang = np.deg2rad(np.arange(0, 360, 45))
    rr = np.where(np.arange(8) % 2 == 0, r, 0.72 * r)
    return np.c_[cx + rr * np.cos(ang), cy + rr * np.sin(ang)]


# ============================================================
# A图：地幔背景 —— 单独大图
# ============================================================

def make_figure_a(state: State, show_water=True, show_carbon=True):
    fig = plt.figure(figsize=(12.6, 7.4), constrained_layout=False)
    ax = fig.add_axes([0.07, 0.09, 0.90, 0.82])

    ax.set_xlim(0, 1200)
    ax.set_ylim(800, -45)

    grad = np.linspace(0, 1, 260)[:, None]
    cmap = LinearSegmentedColormap.from_list("mantle", ["#F8EBD9", "#E9C49E", "#D78357"])
    ax.imshow(grad, extent=[0, 1200, 800, 0], origin="upper", aspect="auto", cmap=cmap, zorder=0)

    ax.fill_between([0, 1200], [-45, -45], [0, 0], color="#EEF5F7", zorder=1)
    ax.fill_between([830, 1200], [-30, -30], [0, 0], color="#A9D8E8", zorder=2)
    ax.plot([0, 1200], [0, 0], color="#46515A", lw=1.2, zorder=3)

    for depth, label in [(410, "410 km"), (660, "660 km")]:
        ax.axhline(depth, color=C_BOUNDARY, ls="--", lw=1.2, alpha=0.8)
        ax.text(18, depth - 10, label, fontsize=12, color=C_BOUNDARY, weight="bold")

    ax.text(38, 255, "上地幔", fontsize=14, weight="bold", color="#654F3E")
    ax.text(38, 540, "地幔过渡带", fontsize=14, weight="bold", color="#654F3E")
    ax.text(38, 735, "下地幔", fontsize=14, weight="bold", color="#654F3E")

    poly = slab_polygon(SLAB_CENTER, 42)
    ax.add_patch(patches.Polygon(poly, closed=True, fc=C_SLAB, ec=C_SLAB_EDGE, lw=2.5, zorder=4))
    ax.plot(SLAB_CENTER[:, 0] - 38, SLAB_CENTER[:, 1], color="#6B625D", lw=6, solid_capstyle="round", zorder=5)

    rng = np.random.default_rng(2026)
    if show_carbon:
        for t in np.linspace(0.08, 0.82, 16):
            p = polyline_point(SLAB_CENTER, t)
            j = rng.normal(0, 7, 2)
            ax.scatter(p[0] + j[0], p[1] + j[1], s=28, c=C_CARBON, marker="o", alpha=0.82, zorder=6)

    if show_water:
        for t in np.linspace(0.10, 0.79, 14):
            p = polyline_point(SLAB_CENTER, t)
            j = rng.normal(0, 7, 2)
            ax.scatter(p[0] + j[0], p[1] + j[1], s=42, c=C_WATER, marker="h", alpha=0.90, ec="white", lw=0.4, zorder=6)

    # 参考板片段：黄色星形，意义单独标清
    packet_t = 0.48 + 0.38 * smoothstep(state.s, 0.00, 0.30)
    packet = polyline_point(SLAB_CENTER, packet_t)
    ax.scatter([packet[0]], [packet[1]], s=220, marker="*", fc="#FFD86B", ec="#8D6B16", lw=1.2, zorder=10)
    ax.annotate(
        "参考板片段\n（只用于跟踪同一段板片）",
        xy=(packet[0], packet[1]),
        xytext=(720, 690),
        arrowprops=dict(arrowstyle="->", color="#795E1B", lw=1.4),
        fontsize=12,
        color="#795E1B",
        weight="bold",
        ha="left",
        va="center",
        zorder=11,
    )

    zone = (510, 650)
    ax.add_patch(patches.Circle(zone, 50, fill=False, ec=C_GOLD, lw=2.4, ls="--", zorder=8))
    ax.annotate(
        "660 km 反应区",
        xy=zone,
        xytext=(720, 610),
        arrowprops=dict(arrowstyle="->", color=C_GREY, lw=1.3),
        fontsize=12,
        color=C_TEXT,
        weight="bold",
    )

    # 来自更热下地幔的热输入：大而清晰的红色箭头
    if state.heat_transfer > 0.02:
        for dx in (-45, 0, 45):
            ax.annotate(
                "",
                xy=(zone[0] + dx, 630),
                xytext=(zone[0] + dx, 755),
                arrowprops=dict(arrowstyle="-|>", color=C_HOT, lw=2.6, alpha=0.45 + 0.50 * state.heat_transfer),
                zorder=7,
            )
        ax.text(630, 760, "较热下地幔 → 冷板片：热输入", fontsize=12, color=C_HOT, weight="bold", ha="left")

    # A图 legend：严格放在0–100 km左侧黄色区域，2行3列，不碰蓝色板片
    lx, ly, lwid, lhei = 28, 12, 710, 90
    ax.add_patch(
        patches.FancyBboxPatch(
            (lx, ly), lwid, lhei,
            boxstyle="round,pad=0.5,rounding_size=5",
            fc="white", ec="#D2D8DD", lw=1.0, alpha=0.97, zorder=20,
        )
    )
    ax.text(lx + 18, ly + 19, "图 A 图例", fontsize=12.5, weight="bold", color=C_TEXT, zorder=21)

    items = [
        ("slab", "冷的含水俯冲板片"),
        ("water", "H2O / 含水组分"),
        ("carbon", "俯冲碳载体"),
        ("crust", "碳酸盐化/蚀变洋壳"),
        ("parcel", "参考板片段"),
        ("heat", "来自下地幔的热输入"),
    ]
    cols = [lx + 25, lx + 255, lx + 490]
    rows_y = [ly + 44, ly + 71]
    for idx, (kind, label) in enumerate(items):
        col = idx % 3
        row = idx // 3
        x0 = cols[col]
        y0 = rows_y[row]
        if kind == "slab":
            ax.plot([x0, x0 + 34], [y0, y0], color=C_SLAB, lw=8, zorder=21)
        elif kind == "water":
            ax.scatter([x0 + 17], [y0], s=48, c=C_WATER, marker="h", ec="white", lw=0.5, zorder=21)
        elif kind == "carbon":
            ax.scatter([x0 + 17], [y0], s=34, c=C_CARBON, marker="o", zorder=21)
        elif kind == "crust":
            ax.plot([x0, x0 + 34], [y0, y0], color="#6B625D", lw=5, zorder=21)
        elif kind == "parcel":
            ax.scatter([x0 + 17], [y0], s=70, marker="*", fc="#FFD86B", ec="#8D6B16", lw=0.8, zorder=21)
        elif kind == "heat":
            ax.annotate("", xy=(x0 + 17, y0 - 7), xytext=(x0 + 17, y0 + 8), arrowprops=dict(arrowstyle="-|>", color=C_HOT, lw=2.0), zorder=21)
        ax.text(x0 + 45, y0 + 1, label, fontsize=11.3, va="center", color=C_TEXT, zorder=21)

    # 当前状态框放在左侧，不压板片
    ax.text(
        38, 145,
        f"概念时间：{state.time_myr:.1f} Myr\n深度：{state.depth:.0f} km   压力：≈{state.pressure:.1f} GPa\n板片局部温度：≈{state.temperature:.0f} °C",
        fontsize=12,
        color=C_TEXT,
        va="top",
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="#D2D8DD", alpha=0.96),
        zorder=20,
    )

    ax.set_title("图 A  俯冲背景：水、碳、板片运动与 660 km 附近加热", loc="left", fontsize=17, weight="bold", color=C_TEXT, pad=12)
    ax.set_ylabel("深度（km）", fontsize=13)
    ax.set_xticks([])
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    return fig


# ============================================================
# B图：660 km反应区 —— 主动画
# ============================================================

def fluid_positions(state, n=30):
    rng = np.random.default_rng(17)
    x = rng.uniform(0.8, 9.2, n)
    phase = rng.uniform(0, 1, n)
    migration = smoothstep(state.time_myr, 20.0, 39.0)
    y = 1.05 + 4.5 * clamp(migration - 0.55 * phase)
    x += 0.22 * np.sin(9 * phase + 0.28 * state.time_myr)
    return x, y


def _draw_reaction_main(ax, state: State, show_water=True):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

    ny, nx = 180, 220
    yy = np.linspace(0, 8, ny)[:, None]
    xx = np.linspace(0, 10, nx)[None, :]
    thermal_strength = 0.12 + 0.88 * state.heat_transfer
    field = 0.18 + 0.65 * (1 - yy / 8.0) * thermal_strength + 0.08 * np.exp(-((xx - 5.0) ** 2) / 8.0)
    cmap = LinearSegmentedColormap.from_list("zoom", ["#6698C5", "#A8C9DC", "#E5C5A7", "#D6724D"])
    ax.imshow(field, extent=[0, 10, 0, 8], origin="lower", cmap=cmap, vmin=0.15, vmax=0.95, alpha=0.98, zorder=0)

    ax.plot([0, 10], [0.55, 0.55], color="#9B4938", lw=2.2)
    ax.plot([0, 10], [7.45, 7.45], color=C_SLAB_EDGE, lw=2.2)
    ax.text(0.35, 7.70, "较冷的板片内部", fontsize=13, color="#285A7F", weight="bold")
    ax.text(0.35, 0.18, "较热的下地幔侧", fontsize=13, color="#8A3B2D", weight="bold")

    hydration = clamp(0.22 + 0.70 * state.rehydration - 0.50 * state.second_dehydration)
    if show_water:
        rng = np.random.default_rng(29)
        hx = rng.uniform(0.8, 9.2, 18)
        hy = rng.uniform(4.7, 7.0, 18)
        ax.scatter(hx, hy, s=58, c=C_WATER, marker="h", alpha=0.22 + 0.68 * hydration, ec="white", lw=0.5, zorder=2)

    # 脱水源区
    if state.dehydration > 0.02:
        for k in range(5):
            ax.scatter([1.5 + 1.75 * k], [1.0], s=95, c=C_FLUID, marker="o", ec="white", lw=0.7, alpha=0.30 + 0.65 * state.dehydration, zorder=4)
        ax.text(8.85, 1.0, "脱水源区", fontsize=12, color="#276D83", weight="bold", ha="right", va="center")

    # 迁移流体
    if state.time_myr > 15:
        px, py = fluid_positions(state)
        nvis = int(round(5 + 25 * state.fluid))
        ax.scatter(px[:nvis], py[:nvis], s=48, c=C_FLUID, marker="o", ec="white", lw=0.5, alpha=0.86, zorder=5)
        for x0 in (2.2, 5.0, 7.8):
            ax.annotate("", xy=(x0, 5.3), xytext=(x0, 1.55), arrowprops=dict(arrowstyle="-|>", color=C_FLUID, lw=2.0, alpha=0.25 + 0.65 * state.rehydration), zorder=5)
        if state.fluid > 0.20:
            ax.text(5.0, 5.55, "富 H2O 流体向较冷板片内部迁移", fontsize=12, color="#1F7188", weight="bold", ha="center")

    # 还原残余流体区
    if state.reducing > 0.03:
        ax.add_patch(
            patches.Ellipse(
                (5.0, 4.0),
                3.3 + 0.7 * state.reducing,
                1.3 + 0.35 * state.reducing,
                fc=C_REDUCED,
                ec="white",
                lw=1.0,
                alpha=0.10 + 0.36 * state.reducing,
                zorder=3,
            )
        )
        ax.text(7.2, 4.05, "强还原的残余流体", fontsize=12, color="#294139", weight="bold", va="center")

    # 周围矿物相：形状不同，避免“全是点”
    rng = np.random.default_rng(81)
    mx = rng.uniform(0.8, 9.2, 16)
    my = rng.uniform(2.0, 6.8, 16)

    if state.time_myr > 28:
        ax.scatter(mx, my, s=55, c=C_RING, marker="o", alpha=0.18 + 0.70 * state.ringwoodite, zorder=2)

    phase_total = state.bridgmanite + state.ferropericlase
    if phase_total > 0.02:
        split = 10
        ax.scatter(mx[:split], my[:split], s=58, c=C_BDM, marker="s", alpha=0.15 + 0.78 * phase_total, zorder=3)
        ax.scatter(mx[split:], my[split:], s=62, c=C_FPER, marker="D", alpha=0.15 + 0.78 * phase_total, zorder=3)

    # 金刚石连续生长
    if state.growth > 0.005:
        r = 0.25 + 1.35 * state.growth
        verts = diamond_vertices(5.0, 4.05, r)
        ax.add_patch(patches.Polygon(verts, closed=True, fc=C_DIAMOND, ec=C_DIAMOND_EDGE, lw=2.8, alpha=0.96, zorder=8))

        for frac in (0.48, 0.72):
            if state.growth > frac:
                v2 = diamond_vertices(5.0, 4.05, r * frac)
                ax.add_patch(patches.Polygon(v2, closed=True, fill=False, ec="#8BC6DD", lw=1.2, alpha=0.80, zorder=9))

        if state.growth > 0.16:
            ax.scatter([4.72], [4.25], s=90, c=C_RING, marker="o", ec="white", lw=0.9, zorder=11)

        if state.bridgmanite > 0.10 and state.growth > 0.40:
            ax.scatter([5.28], [4.15], s=86, c=C_BDM, marker="s", ec="white", lw=0.9, zorder=11)

        if state.ferropericlase > 0.05 and state.growth > 0.40:
            ax.scatter([5.05], [3.62], s=92, c=C_FPER, marker="D", ec="white", lw=0.9, zorder=11)

        ax.text(5.0, 2.18, "正在生长的金刚石", ha="center", fontsize=12.5, color="#326D85", weight="bold")


def make_figure_b(state: State, show_water=True):
    fig = plt.figure(figsize=(12.6, 7.4), constrained_layout=False)
    gs = fig.add_gridspec(
        2, 1,
        height_ratios=[0.78, 0.22],
        left=0.045, right=0.975, bottom=0.06, top=0.92, hspace=0.10,
    )
    ax = fig.add_subplot(gs[0, 0])
    leg = fig.add_subplot(gs[1, 0])

    _draw_reaction_main(ax, state, show_water=show_water)
    ax.set_title("图 B  660 km 反应区：脱水、流体迁移、还原分馏与金刚石生长", loc="left", fontsize=17, weight="bold", color=C_TEXT, pad=12)

    # B图专用 legend：完全在图下方，分三行排布，绝不覆盖主图
    leg.set_xlim(0, 1)
    leg.set_ylim(0, 1)
    leg.axis("off")

    leg.text(0.02, 0.88, "图 B 图例", fontsize=12.5, weight="bold", color=C_TEXT, va="center")

    # 第一行：水/流体/还原区
    row1 = [
        (0.15, "h", C_WATER, "含水矿物 / 已储存 H2O"),
        (0.50, "o", C_FLUID, "正在迁移的富 H2O 流体"),
    ]
    for x, marker, color, label in row1:
        leg.scatter([x], [0.86], s=80, marker=marker, c=color, ec="white", lw=0.8)
        leg.text(x + 0.03, 0.86, label, fontsize=11.2, va="center", color=C_TEXT)
    leg.add_patch(patches.Ellipse((0.83, 0.86), 0.045, 0.12, fc=C_REDUCED, ec="white", lw=0.7, alpha=0.65))
    leg.text(0.86, 0.86, "强还原残余流体", fontsize=11.2, va="center", color=C_TEXT)

    # 第二行：三种矿物相
    row2 = [
        (0.15, "o", C_RING, "林伍德石"),
        (0.45, "s", C_BDM, "布里奇曼石"),
        (0.75, "D", C_FPER, "铁方镁石"),
    ]
    for x, marker, color, label in row2:
        leg.scatter([x], [0.54], s=80, marker=marker, c=color, ec="white", lw=0.8)
        leg.text(x + 0.03, 0.54, label, fontsize=11.2, va="center", color=C_TEXT)

    # 第三行：过程状态条
    states = [
        ("脱水", state.dehydration, C_FLUID),
        ("再水合", state.rehydration, C_WATER),
        ("还原程度", state.reducing, C_REDUCED),
        ("金刚石生长", state.growth, C_DIAMOND_EDGE),
    ]
    centers = [0.14, 0.38, 0.64, 0.88]
    for center, (label, val, color) in zip(centers, states):
        leg.text(center, 0.27, f"{label}  {100*val:.0f}%", fontsize=11.2, ha="center", weight="bold", color=C_TEXT)
        x0, bw = center - 0.075, 0.15
        leg.add_patch(patches.FancyBboxPatch((x0, 0.09), bw, 0.08, boxstyle="round,pad=0.003,rounding_size=0.01", fc="#E6EBEE", ec="#D2D9DD", lw=0.5))
        if val > 0:
            leg.add_patch(patches.FancyBboxPatch((x0, 0.09), bw*val, 0.08, boxstyle="round,pad=0.003,rounding_size=0.01", fc=color, ec="none", alpha=0.95))

    return fig


# ============================================================
# C图：P–T与动力学 —— 单独大图
# ============================================================

def make_figure_c(state: State):
    fig = plt.figure(figsize=(12.6, 7.4), constrained_layout=False)
    gs = fig.add_gridspec(
        2, 2,
        width_ratios=[0.48, 0.52],
        height_ratios=[0.84, 0.16],
        left=0.07, right=0.97, bottom=0.08, top=0.89,
        wspace=0.20, hspace=0.10,
    )
    ax_pt = fig.add_subplot(gs[0, 0])
    ax_dyn = fig.add_subplot(gs[0, 1])
    ax_leg = fig.add_subplot(gs[1, :])

    # P-T路径
    samples = np.linspace(0, max(state.s, 0.001), 180)
    t_samples = samples * TOTAL_TIME_MYR
    depth_path, T_path, *_ = _drivers_at_time(t_samples)
    P_path = pressure_from_depth(depth_path)

    ax_pt.axhline(23.5, color=C_BOUNDARY, ls="--", lw=1.3)
    ax_pt.text(1715, 23.2, "约660 km", fontsize=11.5, ha="right", color=C_BOUNDARY)
    ax_pt.plot(T_path, P_path, color="#485867", lw=2.6)
    ax_pt.scatter([state.temperature], [state.pressure], s=120, c=C_GOLD, ec="white", lw=1.0, zorder=5)
    ax_pt.text(940, 17.0, "瓦兹利石 /\n林伍德石", fontsize=11.5, ha="center", color="#3E7547", weight="bold")
    ax_pt.text(1460, 24.25, "布里奇曼石 +\n铁方镁石", fontsize=11.5, ha="center", color="#6E527B", weight="bold")
    ax_pt.set_xlim(800, 1750)
    ax_pt.set_ylim(25.0, 12.0)
    ax_pt.set_xlabel("温度（°C）")
    ax_pt.set_ylabel("压力（GPa）")
    ax_pt.set_title("P–T 路径", fontsize=16, weight="bold", loc="left")
    ax_pt.spines[["top", "right"]].set_visible(False)

    # 动力学变量随时间
    tt = np.linspace(0, TOTAL_TIME_MYR, 240)
    _z, _T, _heat, D, R, F, red, phase, _D2 = _drivers_at_time(tt)
    growth = np.array([_diamond_growth_at_time(x) for x in tt])

    curves = [
        (D, "脱水", C_FLUID),
        (R, "再水合", C_WATER),
        (F, "自由流体", "#2289A4"),
        (red, "还原程度", C_REDUCED),
        (growth, "金刚石生长", C_GOLD),
        (phase, "林伍德石→布里奇曼石+铁方镁石", C_BDM),
    ]
    handles = []
    labels = []
    for yy, label, color in curves:
        h, = ax_dyn.plot(tt, yy, lw=2.5, label=label, color=color)
        handles.append(h)
        labels.append(label)

    ax_dyn.axvline(state.time_myr, color="#444", ls="--", lw=1.4)
    ax_dyn.scatter([state.time_myr], [state.growth], s=80, c=C_GOLD, ec="white", lw=0.8, zorder=6)
    ax_dyn.set_xlim(0, TOTAL_TIME_MYR)
    ax_dyn.set_ylim(0, 1.05)
    ax_dyn.set_xlabel("概念时间（Myr，仅用于动画）")
    ax_dyn.set_ylabel("归一化过程变量（0–1）")
    ax_dyn.set_title("连续动力学变量", fontsize=16, weight="bold", loc="left")
    ax_dyn.grid(alpha=0.18)
    ax_dyn.spines[["top", "right"]].set_visible(False)

    # C图 legend 独立放在图下方，不覆盖曲线，也不允许出边界
    ax_leg.axis("off")
    ax_leg.legend(
        handles, labels,
        loc="center",
        ncol=3,
        frameon=False,
        fontsize=11.0,
        handlelength=2.8,
        columnspacing=2.2,
    )
    ax_leg.text(
        0.5, 0.03,
        "注意：时间、反应速率和相比例均为教学代理，不用于天然样品定量反演。",
        transform=ax_leg.transAxes,
        ha="center", va="bottom",
        fontsize=11.0, color=C_GREY,
    )

    fig.suptitle("图 C  P–T 轨迹与降阶动力学", fontsize=18, weight="bold", color=C_TEXT, y=0.97)
    return fig


# ============================================================
# Streamlit
# ============================================================


# ============================================================
# 单张总图：A + B + C 保持在同一画布
# 只重排版，不拆图、不改科学过程
# ============================================================

STAGE_NOTE_CN = [
    "冷板片携带水和碳进入地幔过渡带。",
    "接近 660 km 后，较热下地幔向冷板片传热，含水相开始脱水。",
    "富 H2O 流体向较冷板片内部迁移，并发生再水合。",
    "水被重新固定后，剩余流体持续分馏并变得强还原，金刚石开始成核。",
    "金刚石持续生长，并记录过渡带矿物包裹体。",
    "继续升温后，林伍德石转变为布里奇曼石 + 铁方镁石，并被后期金刚石捕获。",
]


def _draw_A_combined(ax, state: State, show_water=True, show_carbon=True):
    ax.set_xlim(0, 1200)
    ax.set_ylim(800, -45)

    grad = np.linspace(0, 1, 260)[:, None]
    cmap = LinearSegmentedColormap.from_list(
        "mantle_combined", ["#F8EBD9", "#E9C49E", "#D78357"]
    )
    ax.imshow(
        grad, extent=[0, 1200, 800, 0], origin="upper",
        aspect="auto", cmap=cmap, zorder=0
    )

    ax.fill_between([0, 1200], [-45, -45], [0, 0], color="#EEF5F7", zorder=1)
    ax.fill_between([830, 1200], [-30, -30], [0, 0], color="#A9D8E8", zorder=2)
    ax.plot([0, 1200], [0, 0], color="#46515A", lw=1.0, zorder=3)

    for depth, label in [(410, "410 km"), (660, "660 km")]:
        ax.axhline(depth, color=C_BOUNDARY, ls="--", lw=1.0, alpha=0.82)
        ax.text(18, depth - 9, label, fontsize=10.5, color=C_BOUNDARY, weight="bold")

    ax.text(38, 255, "上地幔", fontsize=12.5, weight="bold", color="#654F3E")
    ax.text(38, 540, "地幔过渡带", fontsize=12.5, weight="bold", color="#654F3E")
    ax.text(38, 735, "下地幔", fontsize=12.5, weight="bold", color="#654F3E")

    poly = slab_polygon(SLAB_CENTER, 42)
    ax.add_patch(
        patches.Polygon(
            poly, closed=True, fc=C_SLAB, ec=C_SLAB_EDGE, lw=2.2, zorder=4
        )
    )
    ax.plot(
        SLAB_CENTER[:, 0] - 38, SLAB_CENTER[:, 1],
        color="#6B625D", lw=5.0, solid_capstyle="round", zorder=5
    )

    rng = np.random.default_rng(2026)
    if show_carbon:
        for t in np.linspace(0.08, 0.82, 15):
            p = polyline_point(SLAB_CENTER, t)
            j = rng.normal(0, 7, 2)
            ax.scatter(
                p[0] + j[0], p[1] + j[1],
                s=24, c=C_CARBON, marker="o", alpha=0.82, zorder=6
            )

    if show_water:
        for t in np.linspace(0.10, 0.79, 13):
            p = polyline_point(SLAB_CENTER, t)
            j = rng.normal(0, 7, 2)
            ax.scatter(
                p[0] + j[0], p[1] + j[1],
                s=34, c=C_WATER, marker="h",
                alpha=0.90, ec="white", lw=0.35, zorder=6
            )

    # 参考板片段
    packet_t = 0.48 + 0.38 * smoothstep(state.s, 0.00, 0.30)
    packet = polyline_point(SLAB_CENTER, packet_t)
    ax.scatter(
        [packet[0]], [packet[1]], s=145, marker="*",
        fc="#FFD86B", ec="#8D6B16", lw=1.0, zorder=10
    )
    ax.annotate(
        "参考板片段",
        xy=(packet[0], packet[1]),
        xytext=(690, 690),
        arrowprops=dict(arrowstyle="->", color="#795E1B", lw=1.1),
        fontsize=10.5, color="#795E1B", weight="bold",
        ha="left", va="center", zorder=11,
    )

    # 660 km反应区
    zone = (510, 650)
    ax.add_patch(
        patches.Circle(
            zone, 48, fill=False, ec=C_GOLD, lw=2.0, ls="--", zorder=8
        )
    )
    ax.annotate(
        "660 km反应区",
        xy=zone, xytext=(690, 607),
        arrowprops=dict(arrowstyle="->", color=C_GREY, lw=1.1),
        fontsize=10.5, color=C_TEXT, weight="bold",
    )

    # 下地幔热输入
    if state.heat_transfer > 0.02:
        for dx in (-42, 0, 42):
            ax.annotate(
                "", xy=(zone[0] + dx, 630), xytext=(zone[0] + dx, 752),
                arrowprops=dict(
                    arrowstyle="-|>", color=C_HOT, lw=2.2,
                    alpha=0.42 + 0.52 * state.heat_transfer
                ),
                zorder=7,
            )
        ax.text(
            640, 758, "热输入", fontsize=10.5,
            color=C_HOT, weight="bold", ha="left"
        )

    # 图例：严格放在 0–100 km 左侧黄色区域；2列×3行
    lx, ly, lwid, lhei = 28, 10, 690, 92
    ax.add_patch(
        patches.FancyBboxPatch(
            (lx, ly), lwid, lhei,
            boxstyle="round,pad=0.5,rounding_size=5",
            fc="white", ec="#D2D8DD", lw=0.9, alpha=0.97, zorder=20,
        )
    )
    ax.text(
        lx + 16, ly + 18, "A 图例",
        fontsize=11.0, weight="bold", color=C_TEXT, zorder=21
    )

    items = [
        ("slab", "冷的含水板片"),
        ("crust", "碳酸盐化/蚀变洋壳"),
        ("water", "H2O / 含水组分"),
        ("carbon", "俯冲碳载体"),
        ("parcel", "参考板片段"),
        ("heat", "下地幔热输入"),
    ]
    cols = [lx + 22, lx + 360]
    rows_y = [ly + 39, ly + 61, ly + 82]

    for idx, (kind, label) in enumerate(items):
        col = idx % 2
        row = idx // 2
        x0 = cols[col]
        y0 = rows_y[row]

        if kind == "slab":
            ax.plot([x0, x0 + 30], [y0, y0], color=C_SLAB, lw=7, zorder=21)
        elif kind == "crust":
            ax.plot([x0, x0 + 30], [y0, y0], color="#6B625D", lw=4.5, zorder=21)
        elif kind == "water":
            ax.scatter([x0 + 15], [y0], s=38, c=C_WATER, marker="h",
                       ec="white", lw=0.4, zorder=21)
        elif kind == "carbon":
            ax.scatter([x0 + 15], [y0], s=28, c=C_CARBON, marker="o", zorder=21)
        elif kind == "parcel":
            ax.scatter([x0 + 15], [y0], s=54, marker="*",
                       fc="#FFD86B", ec="#8D6B16", lw=0.7, zorder=21)
        elif kind == "heat":
            ax.annotate(
                "", xy=(x0 + 15, y0 - 6), xytext=(x0 + 15, y0 + 7),
                arrowprops=dict(arrowstyle="-|>", color=C_HOT, lw=1.7),
                zorder=21,
            )

        ax.text(
            x0 + 40, y0 + 1, label,
            fontsize=9.6, va="center", color=C_TEXT, zorder=21
        )

    ax.text(
        38, 138,
        f"概念时间 {state.time_myr:.1f} Myr\n"
        f"深度 {state.depth:.0f} km  |  ≈{state.pressure:.1f} GPa\n"
        f"板片温度 ≈{state.temperature:.0f} °C",
        fontsize=10.2, color=C_TEXT, va="top",
        bbox=dict(
            boxstyle="round,pad=0.40",
            fc="white", ec="#D2D8DD", alpha=0.96
        ),
        zorder=20,
    )

    ax.set_title(
        "A  地幔背景：水/碳输入与 660 km 加热",
        loc="left", fontsize=14.0, weight="bold", color=C_TEXT, pad=10
    )
    ax.set_ylabel("深度（km）", fontsize=11.5)
    ax.set_xticks([])
    ax.spines[["top", "right", "bottom"]].set_visible(False)


def _draw_B_combined(ax, state: State, show_water=True):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("auto")
    ax.axis("off")

    ny, nx = 180, 220
    yy = np.linspace(0, 8, ny)[:, None]
    xx = np.linspace(0, 10, nx)[None, :]
    thermal_strength = 0.12 + 0.88 * state.heat_transfer
    field = (
        0.18
        + 0.65 * (1 - yy / 8.0) * thermal_strength
        + 0.08 * np.exp(-((xx - 5.0) ** 2) / 8.0)
    )
    cmap = LinearSegmentedColormap.from_list(
        "zoom_combined", ["#6698C5", "#A8C9DC", "#E5C5A7", "#D6724D"]
    )
    ax.imshow(
        field, extent=[0, 10, 0, 8], origin="lower",
        cmap=cmap, vmin=0.15, vmax=0.95,
        alpha=0.98, zorder=0, aspect="auto"
    )

    ax.plot([0, 10], [0.55, 0.55], color="#9B4938", lw=1.8)
    ax.plot([0, 10], [7.45, 7.45], color=C_SLAB_EDGE, lw=1.8)
    ax.text(
        0.30, 7.68, "较冷板片内部",
        fontsize=10.5, color="#285A7F", weight="bold"
    )
    ax.text(
        0.30, 0.16, "较热下地幔侧",
        fontsize=10.5, color="#8A3B2D", weight="bold"
    )

    # 含水矿物
    hydration = clamp(
        0.22 + 0.70 * state.rehydration - 0.50 * state.second_dehydration
    )
    if show_water:
        rng = np.random.default_rng(29)
        hx = rng.uniform(0.8, 9.2, 18)
        hy = rng.uniform(4.7, 7.0, 18)
        ax.scatter(
            hx, hy, s=42, c=C_WATER, marker="h",
            alpha=0.22 + 0.68 * hydration,
            ec="white", lw=0.45, zorder=2
        )

    # 脱水源区
    if state.dehydration > 0.02:
        for k in range(5):
            ax.scatter(
                [1.5 + 1.75 * k], [1.0],
                s=76, c=C_FLUID, marker="o",
                ec="white", lw=0.6,
                alpha=0.30 + 0.65 * state.dehydration, zorder=4
            )
        ax.text(
            8.80, 1.0, "脱水源区",
            fontsize=9.8, color="#276D83",
            weight="bold", ha="right", va="center"
        )

    # 流体迁移
    if state.time_myr > 15:
        px, py = fluid_positions(state)
        nvis = int(round(5 + 25 * state.fluid))
        ax.scatter(
            px[:nvis], py[:nvis],
            s=38, c=C_FLUID, marker="o",
            ec="white", lw=0.45, alpha=0.86, zorder=5
        )
        for x0 in (2.2, 5.0, 7.8):
            ax.annotate(
                "", xy=(x0, 5.3), xytext=(x0, 1.55),
                arrowprops=dict(
                    arrowstyle="-|>", color=C_FLUID, lw=1.7,
                    alpha=0.25 + 0.65 * state.rehydration
                ),
                zorder=5,
            )
        if state.fluid > 0.20:
            ax.text(
                5.0, 5.56, "富 H2O 流体向上迁移",
                fontsize=10.0, color="#1F7188",
                weight="bold", ha="center"
            )

    # 还原残余流体
    if state.reducing > 0.03:
        ax.add_patch(
            patches.Ellipse(
                (5.0, 4.0),
                3.3 + 0.7 * state.reducing,
                1.3 + 0.35 * state.reducing,
                fc=C_REDUCED, ec="white", lw=0.9,
                alpha=0.10 + 0.36 * state.reducing, zorder=3,
            )
        )
        ax.text(
            7.05, 4.05, "强还原残余流体",
            fontsize=9.8, color="#294139",
            weight="bold", va="center"
        )

    # 矿物相
    rng = np.random.default_rng(81)
    mx = rng.uniform(0.8, 9.2, 16)
    my = rng.uniform(2.0, 6.8, 16)

    if state.time_myr > 28:
        ax.scatter(
            mx, my, s=45, c=C_RING, marker="o",
            alpha=0.18 + 0.70 * state.ringwoodite, zorder=2
        )

    phase_total = state.bridgmanite + state.ferropericlase
    if phase_total > 0.02:
        split = 10
        ax.scatter(
            mx[:split], my[:split], s=48, c=C_BDM, marker="s",
            alpha=0.15 + 0.78 * phase_total, zorder=3
        )
        ax.scatter(
            mx[split:], my[split:], s=52, c=C_FPER, marker="D",
            alpha=0.15 + 0.78 * phase_total, zorder=3
        )

    # 金刚石
    if state.growth > 0.005:
        r = 0.25 + 1.35 * state.growth
        verts = diamond_vertices(5.0, 4.05, r)
        ax.add_patch(
            patches.Polygon(
                verts, closed=True, fc=C_DIAMOND,
                ec=C_DIAMOND_EDGE, lw=2.4, alpha=0.96, zorder=8
            )
        )

        for frac in (0.48, 0.72):
            if state.growth > frac:
                v2 = diamond_vertices(5.0, 4.05, r * frac)
                ax.add_patch(
                    patches.Polygon(
                        v2, closed=True, fill=False,
                        ec="#8BC6DD", lw=1.0, alpha=0.80, zorder=9
                    )
                )

        if state.growth > 0.16:
            ax.scatter(
                [4.72], [4.25], s=68, c=C_RING, marker="o",
                ec="white", lw=0.8, zorder=11
            )

        if state.bridgmanite > 0.10 and state.growth > 0.40:
            ax.scatter(
                [5.28], [4.15], s=66, c=C_BDM, marker="s",
                ec="white", lw=0.8, zorder=11
            )

        if state.ferropericlase > 0.05 and state.growth > 0.40:
            ax.scatter(
                [5.05], [3.62], s=70, c=C_FPER, marker="D",
                ec="white", lw=0.8, zorder=11
            )

        ax.text(
            5.0, 2.12, "正在生长的金刚石",
            ha="center", fontsize=10.2,
            color="#326D85", weight="bold"
        )

    ax.set_title(
        "B  660 km 反应区：流体—氧化还原—金刚石生长",
        loc="left", fontsize=14.0, weight="bold", color=C_TEXT, pad=10
    )


def _draw_B_legend_combined(ax, state: State):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.00, 0.91, "B 图例",
        fontsize=10.8, weight="bold", color=C_TEXT, va="center"
    )

    # 第一行
    row1 = [
        (0.12, "h", C_WATER, "含水矿物/储存 H2O"),
        (0.46, "o", C_FLUID, "迁移的富 H2O 流体"),
    ]
    for x, marker, color, label in row1:
        ax.scatter([x], [0.88], s=58, marker=marker, c=color, ec="white", lw=0.6)
        ax.text(x + 0.025, 0.88, label, fontsize=8.8, va="center", color=C_TEXT)

    ax.add_patch(
        patches.Ellipse(
            (0.82, 0.88), 0.048, 0.13,
            fc=C_REDUCED, ec="white", lw=0.5, alpha=0.65
        )
    )
    ax.text(
        0.85, 0.88, "强还原残余流体",
        fontsize=8.8, va="center", color=C_TEXT
    )

    # 第二行矿物
    row2 = [
        (0.13, "o", C_RING, "林伍德石"),
        (0.46, "s", C_BDM, "布里奇曼石"),
        (0.76, "D", C_FPER, "铁方镁石"),
    ]
    for x, marker, color, label in row2:
        ax.scatter([x], [0.57], s=58, marker=marker, c=color, ec="white", lw=0.6)
        ax.text(x + 0.025, 0.57, label, fontsize=8.8, va="center", color=C_TEXT)

    # 第三行状态条
    states = [
        ("脱水", state.dehydration, C_FLUID),
        ("再水合", state.rehydration, C_WATER),
        ("还原", state.reducing, C_REDUCED),
        ("生长", state.growth, C_DIAMOND_EDGE),
    ]
    centers = [0.13, 0.38, 0.63, 0.87]
    for center, (label, val, color) in zip(centers, states):
        ax.text(
            center, 0.31, f"{label} {100*val:.0f}%",
            fontsize=8.7, ha="center", weight="bold", color=C_TEXT
        )
        x0, bw = center - 0.072, 0.144
        ax.add_patch(
            patches.FancyBboxPatch(
                (x0, 0.10), bw, 0.10,
                boxstyle="round,pad=0.003,rounding_size=0.01",
                fc="#E6EBEE", ec="#D2D9DD", lw=0.45
            )
        )
        if val > 0:
            ax.add_patch(
                patches.FancyBboxPatch(
                    (x0, 0.10), bw * val, 0.10,
                    boxstyle="round,pad=0.003,rounding_size=0.01",
                    fc=color, ec="none", alpha=0.95
                )
            )


def _draw_C_pt_combined(ax, state: State):
    samples = np.linspace(0, max(state.s, 0.001), 160)
    t_samples = samples * TOTAL_TIME_MYR
    depth_path, T_path, *_ = _drivers_at_time(t_samples)
    P_path = pressure_from_depth(depth_path)

    ax.axhline(23.5, color=C_BOUNDARY, ls="--", lw=1.0)
    ax.text(
        1710, 23.2, "约660 km",
        fontsize=9.0, ha="right", color=C_BOUNDARY
    )
    ax.plot(T_path, P_path, color="#485867", lw=2.1)
    ax.scatter(
        [state.temperature], [state.pressure],
        s=85, c=C_GOLD, ec="white", lw=0.8, zorder=5
    )

    ax.text(
        960, 17.0, "瓦兹利石/\n林伍德石",
        fontsize=9.0, ha="center",
        color="#3E7547", weight="bold"
    )
    ax.text(
        1460, 24.15, "布里奇曼石+\n铁方镁石",
        fontsize=9.0, ha="center",
        color="#6E527B", weight="bold"
    )

    ax.set_xlim(800, 1750)
    ax.set_ylim(25.0, 12.0)
    ax.set_xlabel("温度（°C）", fontsize=10.0)
    ax.set_ylabel("压力（GPa）", fontsize=10.0)
    ax.tick_params(labelsize=8.8)
    ax.set_title(
        "C  P–T 路径",
        fontsize=13.0, weight="bold", loc="left", color=C_TEXT, pad=9
    )
    ax.spines[["top", "right"]].set_visible(False)


def _draw_C_note_combined(ax, state: State):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.02, 0.92, f"阶段 {state.stage + 1}/6",
        fontsize=11.5, weight="bold", color=C_GOLD, va="top"
    )
    ax.text(
        0.02, 0.72, state.stage_name,
        fontsize=11.0, weight="bold", color=C_TEXT,
        va="top", wrap=True
    )
    ax.text(
        0.02, 0.48, STAGE_NOTE_CN[state.stage],
        fontsize=9.4, color="#4D5963",
        va="top", wrap=True, linespacing=1.35
    )
    ax.text(
        0.02, 0.11,
        f"当前：{state.depth:.0f} km | ≈{state.pressure:.1f} GPa | "
        f"{state.temperature:.0f} °C",
        fontsize=9.2, color=C_GREY, va="bottom"
    )


def _draw_timeline_combined(ax, state: State):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    y = 0.60
    ax.plot(
        [0.035, 0.965], [y, y],
        color="#D0D6DA", lw=5, solid_capstyle="round"
    )
    ax.plot(
        [0.035, 0.035 + 0.93 * state.s], [y, y],
        color=C_GOLD, lw=5, solid_capstyle="round"
    )

    short_labels = [
        "1 俯冲",
        "2 加热/脱水",
        "3 流体/再水合",
        "4 强还原/成核",
        "5 生长/捕获",
        "6 相变",
    ]
    centers = [0.095, 0.255, 0.415, 0.575, 0.735, 0.895]

    for i, (x, label) in enumerate(zip(centers, short_labels)):
        active = i == state.stage
        ax.scatter(
            [x], [y],
            s=105 if active else 42,
            c=C_GOLD if active else "#B8C0C6",
            ec="white", lw=0.9, zorder=4
        )
        ax.text(
            x, 0.22, label,
            fontsize=8.7 if active else 8.2,
            ha="center", va="top",
            color=C_TEXT if active else "#727C84",
            weight="bold" if active else "normal"
        )


def make_figure_combined(state: State, show_water=True, show_carbon=True):
    """
    保留原始总图结构：A左、B中、C右，全部在同一张画布。
    不拆图；只优化中文字体、字号、留白和图例位置。
    """
    fig = plt.figure(figsize=(18.2, 10.2), constrained_layout=False)

    gs = fig.add_gridspec(
        3, 3,
        width_ratios=[1.08, 1.20, 0.78],
        height_ratios=[1.00, 0.30, 0.16],
        left=0.035, right=0.985,
        bottom=0.055, top=0.855,
        wspace=0.22, hspace=0.22,
    )

    ax_a = fig.add_subplot(gs[0:2, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b_leg = fig.add_subplot(gs[1, 1])
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c_note = fig.add_subplot(gs[1, 2])
    ax_time = fig.add_subplot(gs[2, :])

    _draw_A_combined(ax_a, state, show_water=show_water, show_carbon=show_carbon)
    _draw_B_combined(ax_b, state, show_water=show_water)
    _draw_B_legend_combined(ax_b_leg, state)
    _draw_C_pt_combined(ax_c, state)
    _draw_C_note_combined(ax_c_note, state)
    _draw_timeline_combined(ax_time, state)

    fig.suptitle(
        "超深金刚石形成过程可视化",
        fontsize=22, weight="bold", color=C_TEXT, y=0.985
    )
    fig.text(
        0.5, 0.945,
        "主要依据 Nestola et al. (2023)：俯冲 → 660 km 加热/脱水 → 流体迁移/再水合 → "
        "强还原 → 金刚石生长与包裹体记录",
        ha="center", va="center", fontsize=11.5, color=C_GREY
    )
    fig.text(
        0.5, 0.018,
        "概念过程主要依据 Nestola et al. (2023, Nature)；时间、流体量和反应进度为教学降阶变量。",
        ha="center", fontsize=9.2, color=C_GREY
    )

    return fig


# ============================================================
# Streamlit：只显示一张总图，不再拆成 Tab
# ============================================================

def main():
    st.title("💎 超深金刚石形成过程可视化")
    st.caption(
        "保留 A+B+C 同一张总图：左侧地幔背景，中间 660 km 反应区，"
        "右侧 P–T 路径与阶段解释。只优化字体、字号、间距和图例，不再拆图。"
    )

    st.sidebar.header("动画控制")
    progress = st.sidebar.slider("形成过程（%）", 0, 100, 80, 1)
    speed = st.sidebar.select_slider("播放速度", ["慢", "正常", "快"], value="正常")
    show_water = st.sidebar.checkbox("显示水/含水组分", value=True)
    show_carbon = st.sidebar.checkbox("显示俯冲碳", value=True)

    state = get_state(progress / 100.0)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("阶段", f"{state.stage+1}/6")
    c2.metric("概念时间", f"{state.time_myr:.1f} Myr")
    c3.metric("深度", f"{state.depth:.0f} km", f"≈{state.pressure:.1f} GPa")
    c4.metric("板片温度", f"{state.temperature:.0f} °C")
    c5.metric("金刚石生长", f"{100*state.growth:.0f}%")

    play = st.button("▶ 播放全过程", type="primary", width="stretch")
    slot = st.empty()

    def render(frac):
        current = get_state(frac)
        fig = make_figure_combined(
            current,
            show_water=show_water,
            show_carbon=show_carbon,
        )
        slot.pyplot(fig, width="stretch")
        plt.close(fig)

    render(state.s)

    if play:
        delay = {"慢": 0.14, "正常": 0.07, "快": 0.035}[speed]
        for frac in np.linspace(0, 1, 72):
            render(float(frac))
            time.sleep(delay)

    with st.expander("模型动力学与图中对象说明"):
        st.markdown(
            r"""
### 动力学

**板片运动**

\[
\mathbf{x}_p(t)=\mathbf{x}_{path}[s(t)]
\]

A 图黄色星形只是“参考板片段”，用于跟踪同一段板片，不是天然颗粒。

**660 km 附近加热**

\[
\frac{dT_s}{dt}=\frac{T_m-T_s}{\tau_T}
\]

板片比周围地幔冷；进入过渡带底部后，较热下地幔向冷板片传热。

**流体收支**

\[
F=F_0+0.72D-0.52R+0.42D_2
\]

**金刚石连续生长**

\[
\frac{dG}{dt}=k_g F R_{red}(1-G)
\]

### 图 B 对象

- 青色六边形：含水矿物 / 已储存 H2O
- 浅蓝圆点：正在迁移的富 H2O 流体
- 深绿半透明区：强还原残余流体
- 绿色圆点：林伍德石
- 紫色方块：布里奇曼石
- 橙色菱形：铁方镁石
- 白蓝菱形：正在生长的金刚石
            """
        )

        st.code(
            f"Matplotlib 中文字体：{ZH_FONT}\n"
            f"字体文件：{ZH_FONT_PATH}\n"
            "已验证字体包含“中文金刚石”字形；A/B/C 保持同一张总图。"
        )


if __name__ == "__main__":
    main()
