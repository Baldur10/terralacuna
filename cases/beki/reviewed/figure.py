"""Publication figure for the Beki observation-state demo (matplotlib only)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

BLOCK = 5  # display aggregation: 5x5 pixels of 20 m = 100 m; counts use full resolution
C_REF = "#8fb8de"
C_WATER, C_DRY, C_UNREAD, C_NONE = "#1f5fa8", "#e8dcc0", "#8a8a8a", "#ffffff"
HATCH = "////"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "hatch.color": "#3a3a3a", "hatch.linewidth": 0.6})


def block_mode(a, ncls):
    h, w = (a.shape[0] // BLOCK) * BLOCK, (a.shape[1] // BLOCK) * BLOCK
    b = a[:h, :w].reshape(h // BLOCK, BLOCK, w // BLOCK, BLOCK)
    counts = np.stack([(b == k).sum(axis=(1, 3)) for k in range(ncls)])
    return counts.argmax(0)


def standard_codes(flood):  # 0 nodata, 1 flooded, 2 "unflooded"
    s = np.zeros(flood.shape, np.uint8); s[flood == 1] = 1; s[flood == 0] = 2
    return s


def draw_state(ax, state, flood, title):
    # display codes: 0 not acquired, 1 flood water, 2 permanent/reference water, 3 observed dry, 4 unreadable
    disp = np.zeros(state.shape, np.uint8)
    disp[(state == 1) & (flood == 1)] = 1
    disp[(state == 1) & (flood != 1)] = 2
    disp[state == 2] = 3
    disp[state == 3] = 4
    d = block_mode(disp, 5)
    ax.imshow(d, cmap=ListedColormap([C_NONE, C_WATER, C_REF, C_DRY, C_UNREAD]), vmin=-0.5, vmax=4.5, interpolation="nearest")
    m = (d == 4).astype(float)
    ax.contourf(m, levels=[0.5, 1.5], hatches=[HATCH], colors="none")
    _frame(ax, title)


def draw_standard(ax, flood, title):
    d = block_mode(standard_codes(flood), 3)
    ax.imshow(d, cmap=ListedColormap([C_NONE, C_WATER, C_DRY]), vmin=-0.5, vmax=2.5, interpolation="nearest")
    _frame(ax, title)


def _frame(ax, title):
    ax.set_title(title, fontsize=11, loc="left", fontweight="bold")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#999999")
    # 10 km scale bar (BLOCK*20 m per display pixel)
    px = 10_000 / (BLOCK * 20)
    x0, y0 = 15, ax.get_ylim()[0] - 15
    ax.plot([x0, x0 + px], [y0, y0], color="black", lw=3, solid_capstyle="butt")
    ax.text(x0 + px / 2, y0 - 12, "10 km", ha="center", va="bottom", fontsize=8)


def make(rows, maps, path):
    featured = rows[[r["pass_id"] for r in rows].index(list(maps)[1] if len(maps) > 1 else list(maps)[0])]
    state, flood, _ = maps[featured["pass_id"]]
    fig = plt.figure(figsize=(13, 10.5), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], hspace=0.22, wspace=0.04)
    a1, a2, a3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
    draw_standard(a1, flood, f"A. Published flood-extent layer, {featured['label']}")
    draw_state(a2, state, flood, f"B. Same pass, observation state made visible")
    a1.legend(handles=[Patch(color=C_WATER, label="flooded"), Patch(color=C_DRY, label='"unflooded"'),
                       Patch(facecolor=C_NONE, edgecolor="#999", label="no data")],
              loc="upper right", fontsize=8, framealpha=0.9)
    a2.legend(handles=[Patch(color=C_WATER, label="observed water: flood"),
                       Patch(color=C_REF, label="observed water: permanent/reference"),
                       Patch(color=C_DRY, label="observed dry"),
                       Patch(facecolor=C_UNREAD, hatch=HATCH, edgecolor="#3a3a3a", label="unreadable / masked"),
                       Patch(facecolor=C_NONE, edgecolor="#999", label="not acquired")],
              loc="upper right", fontsize=8, framealpha=0.9)

    labels = [r["label"] for r in rows]
    y = np.arange(len(rows))[::-1]
    fp = np.array([r["in_footprint_pixels"] for r in rows], float)
    wf = np.array([r["observed_water_flood"] for r in rows]) / fp
    wr = np.array([r["observed_water_reference"] for r in rows]) / fp
    w = wf + wr
    d = np.array([r["observed_dry"] for r in rows]) / fp
    u = np.array([r["unreadable_or_masked"] for r in rows]) / fp
    a3.barh(y, wf, color=C_WATER, label="observed water: flood")
    a3.barh(y, wr, left=wf, color=C_REF, label="observed water: permanent/reference")
    a3.barh(y, d, left=w, color=C_DRY, label="observed dry")
    a3.barh(y, u, left=w + d, color=C_UNREAD, hatch=HATCH, edgecolor="#3a3a3a", lw=0, label="unreadable / masked")
    for yi, r in zip(y, rows):
        a3.text(1.01, yi, f"{r['false_dry_share_of_unflooded']:.0%} of 'unflooded' was unreadable\n"
                           f"({r['false_dry_km2']:,.0f} km² shown as dry)", va="center", fontsize=8.5)
    a3.set_yticks(y, [f"{l}\n({r['in_footprint_pixels'] / r['aoi_pixels']:.0%} of box imaged)" for l, r in zip(labels, rows)], fontsize=9)
    a3.set_xlim(0, 1); a3.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    a3.set_xlabel("Share of Sentinel-1 footprint pixels inside the Beki box (20 m pixels)")
    a3.set_title("C. Observation state per monsoon pass, Beki box 90.5–91.4°E, 26.2–26.95°N", loc="left",
                 fontsize=11, fontweight="bold")
    a3.legend(loc="lower left", bbox_to_anchor=(0, 1.08), ncol=4, fontsize=8.5, frameon=False)
    for s in ("top", "right"):
        a3.spines[s].set_visible(False)
    fig.subplots_adjust(right=0.79, left=0.14, top=0.93, bottom=0.115)
    fig.suptitle("Beki basin, Assam: where the flood map says \"dry\", the radar often could not see",
                 x=0.14, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.14, 0.012,
             "Data: Copernicus Emergency Management Service, Global Flood Monitoring (GFM) ensemble flood extent and exclusion "
             "mask, via EODC STAC. Unreadable = GFM exclusion mask = 1.\nMaps aggregated to 100 m for display (majority class); "
             "all numbers counted at 20 m. Panel A stores permanent water as 'unflooded'; panel B shows it as observed water.\n"
             "Observation state only: no ground truth, no claim about actual flooding.",
             fontsize=7.5, color="#444")
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
