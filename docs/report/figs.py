"""Diagrams in a draw.io look (pastel boxes, thin outlines, labelled arrows) for the report."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Rectangle, Ellipse
import datetime as dt

OUT = r"C:\Users\Ganesh Holkundi\OneDrive\Documents\IBM Internship work\kisanmitra\docs\report\images"
COL = {  # fill, edge  (the draw.io default palette)
    "blue": ("#dae8fc", "#6c8ebf"), "green": ("#d5e8d4", "#82b366"), "yellow": ("#fff2cc", "#d6b656"),
    "purple": ("#e1d5e7", "#9673a6"), "red": ("#f8cecc", "#b85450"), "orange": ("#ffe6cc", "#d79b00"),
    "grey": ("#f5f5f5", "#666666"), "white": ("#ffffff", "#6c8ebf"),
}
FONT = "DejaVu Sans"


def canvas(w, h, wu, hu):
    fig = plt.figure(figsize=(w, h), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, wu); ax.set_ylim(0, hu); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, title, sub="", c="blue", fs=8.2, r=1.2, lw=0.9, title_bold=True):
    fc, ec = COL[c]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))
    if sub:
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=fs, fontweight="bold" if title_bold else "normal", family=FONT)
        ax.text(x + w / 2, y + h - 1.6 - fs * 0.62, sub, ha="center", va="top", fontsize=fs - 1.2, family=FONT, linespacing=1.35)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs, fontweight="bold" if title_bold else "normal", family=FONT)


def label(ax, x, y, t, fs=6.6, fc="#d5e8d4"):
    ax.text(x, y, t, ha="center", va="center", fontsize=fs, family=FONT, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc=fc, ec="none"))


def arrow(ax, p1, p2, dashed=False, rad=0.0, lw=1.0, color="#333333"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=8, lw=lw, color=color,
                                 linestyle=(0, (3, 2)) if dashed else "-", connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def save(fig, name):
    fig.savefig(f"{OUT}\\{name}.png", facecolor="white")
    plt.close(fig)


# ---------- Figure 1.1: internship timeline ----------
def timeline():
    fig, ax = canvas(7.2, 2.7, 100, 38)
    start = dt.date(2026, 6, 22); span = (dt.date(2026, 7, 31) - start).days
    X = lambda d: 9 + 84 * (d - start).days / span
    ax.text(50, 36.3, "IBM SkillsBuild Gen AI and Cloud Computing Internship, 2026", ha="center", fontsize=8.5, fontweight="bold", family=FONT)
    bands = [(dt.date(2026, 6, 22), dt.date(2026, 6, 28), "Week 1", "blue"), (dt.date(2026, 6, 29), dt.date(2026, 7, 5), "Week 2", "green"),
             (dt.date(2026, 7, 6), dt.date(2026, 7, 12), "Week 3", "orange"), (dt.date(2026, 7, 13), dt.date(2026, 7, 19), "Week 4", "yellow"),
             (dt.date(2026, 7, 20), dt.date(2026, 7, 26), "Week 5", "purple"), (dt.date(2026, 7, 27), dt.date(2026, 7, 31), "Week 6", "red")]
    for a, b, t, c in bands:
        x0 = X(a) - 0.4; x1 = X(b) + 1.2
        fc, ec = COL[c]
        ax.add_patch(Rectangle((x0, 29), x1 - x0, 5, fc=fc, ec=ec, lw=0.8))
        ax.text((x0 + x1) / 2, 31.5, t, ha="center", va="center", fontsize=7, family=FONT)
    ax.plot([2, 98], [20, 20], color="#222", lw=1.2)
    ax.add_patch(FancyArrowPatch((97, 20), (99, 20), arrowstyle="-|>", mutation_scale=9, lw=1.2, color="#222"))
    ev = [(dt.date(2026, 6, 22), "22 Jun", "Orientation", 1), (dt.date(2026, 6, 25), "25 Jun", "Masterclass 1\nAI and prompt\nengineering", 2),
          (dt.date(2026, 6, 27), "27 Jun", "Masterclass 2\nvibe coding\n(part 1)", 1), (dt.date(2026, 6, 30), "30 Jun", "Masterclass 3\ncloud and vibe\ncoding (part 2)", 2),
          (dt.date(2026, 7, 2), "2 Jul", "Masterclass 4\ncloud data, APIs", 1), (dt.date(2026, 7, 7), "7 Jul", "Masterclass 5\ndeploying on\nAWS", 2),
          (dt.date(2026, 7, 23), "23 Jul", "Project\nsubmission Q&A", 1), (dt.date(2026, 7, 31), "31 Jul", "Internship\ncompleted", 2)]
    for d, ds, t, lvl in ev:
        x = X(d)
        ax.plot([x, x], [20, 24.5], color="#555", lw=0.7, ls=(0, (2, 2)))
        ax.add_patch(Ellipse((x, 20), 1.1, 2.2, fc="#222", ec="#222"))
        label(ax, x, 26.3, ds, fc="#dae8fc", fs=5.6)
        y = 13.5 if lvl == 1 else 5.8
        ax.plot([x, x], [20, y + 3.5], color="#555", lw=0.7, ls=(0, (2, 2)))
        ax.text(x, y + 3, t, ha="center", va="top", fontsize=5.9, family=FONT, linespacing=1.25,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#9673a6", lw=0.7))
    save(fig, "fig_timeline")


# ---------- Figure 4.1: architecture ----------
def architecture():
    fig, ax = canvas(6.0, 7.4, 100, 124)
    box(ax, 2, 112, 44, 10, "Farmer", "Phone or laptop browser", "grey")
    box(ax, 54, 112, 44, 10, "Anyone with the address", "No account and no sign-in", "grey")
    arrow(ax, (24, 112), (24, 104)); arrow(ax, (76, 112), (76, 104))
    ax.add_patch(FancyBboxPatch((2, 70), 96, 34, boxstyle="round,pad=0,rounding_size=1.5", fc=COL["blue"][0], ec=COL["blue"][1], lw=0.9))
    ax.text(50, 101.2, "Client application (web browser)", ha="center", va="center", fontsize=8.6, fontweight="bold", family=FONT)
    box(ax, 5, 85, 42, 12, "Single HTML page", "Hero search, 3-step wizard\nno framework, no build step", "white")
    box(ax, 53, 85, 42, 12, "Three languages", "Telugu, Hindi, English\nread-aloud, recent checks", "white")
    box(ax, 5, 73, 90, 9.5, "Main features", "Weather card, verdict in words, streamed advice, Check my crop, follow-up questions, share", "white")
    label(ax, 31, 66.5, "HTTPS: REST + streaming", fc="#ffffff", fs=6.4)
    arrow(ax, (30, 70), (30, 62))
    ax.add_patch(FancyBboxPatch((2, 17), 62, 45, boxstyle="round,pad=0,rounding_size=1.5", fc=COL["green"][0], ec=COL["green"][1], lw=0.9))
    ax.text(33, 59.2, "Render: one Docker container (non-root)", ha="center", va="center", fontsize=8.4, fontweight="bold", family=FONT)
    box(ax, 5, 46, 27, 9.5, "Validation", "typed inputs, fixed lists", "white", fs=7.4)
    box(ax, 34, 46, 27, 9.5, "Rate limits", "per visitor and global", "white", fs=7.4)
    ax.add_patch(FancyBboxPatch((5, 27), 56, 17, boxstyle="round,pad=0,rounding_size=1.2", fc=COL["yellow"][0], ec=COL["yellow"][1], lw=0.9))
    ax.text(33, 41.5, "FastAPI service (8 routes)", ha="center", va="center", fontsize=8, fontweight="bold", family=FONT)
    box(ax, 7, 29, 17, 9, "/places\n/weather", "", "white", fs=6.4, title_bold=False)
    box(ax, 25.5, 29, 17, 9, "/predict\n/check", "", "white", fs=6.4, title_bold=False)
    box(ax, 44, 29, 15.5, 9, "/explain\n/ask", "", "white", fs=6.4, title_bold=False)
    box(ax, 5, 19, 56, 6.5, "Random Forest, soil map, crop profiles, regions, districts", "", "white", fs=6.6, title_bold=False)
    box(ax, 70, 38, 28, 22, "Open-Meteo", "Weather archive\nand forecast,\nplace search\n(free, no key)", "purple", fs=7.8)
    arrow(ax, (64, 51), (70, 51))
    box(ax, 70, 14, 28, 20, "Google Gemini", "Text model with\nfallback chain\n(key on server)", "purple", fs=7.8)
    arrow(ax, (64, 24), (70, 24))
    arrow(ax, (33, 17), (33, 11.5))
    ax.add_patch(FancyBboxPatch((2, 1), 96, 10, boxstyle="round,pad=0,rounding_size=1.2", fc=COL["yellow"][0], ec=COL["yellow"][1], lw=0.9))
    ax.text(50, 8.2, "Access and safety rules", ha="center", fontsize=7.6, fontweight="bold", family=FONT)
    ax.text(50, 4.3, "The Gemini key stays on the server. The model chooses the crop; Gemini only explains it.\nNo fertiliser or pesticide doses. Nothing about the farmer is stored on the server.",
            ha="center", fontsize=6.2, family=FONT, linespacing=1.4)
    save(fig, "architecture")


# ---------- Figure 4.2: technical approach ----------
def approach():
    fig, ax = canvas(5.2, 7.4, 100, 142)
    def step(y, h, n, title, sub, c):
        box(ax, 18, y, 64, h, f"Step {n} - {title}", sub, c, fs=7.8, r=2.2)
    step(126, 13, 1, "Input", "district or village, season, water,\nsoil in words (or exact values)", "blue")
    label(ax, 50, 121.3, "place and season")
    step(100, 16, 2, "Weather", "Open-Meteo: average of the last 5\nmatching seasons (temperature,\nhumidity, rainfall)", "purple")
    label(ax, 50, 95.5, "seven model inputs")
    step(76, 15, 3, "Model", "Random Forest (noise-trained):\nprobability for each of 22 crops", "orange")
    label(ax, 50, 71.2, "ranked crops")
    pts = [(50, 70), (82, 52), (50, 34), (18, 52)]
    ax.add_patch(Polygon(pts, closed=True, fc=COL["red"][0], ec=COL["red"][1], lw=0.9))
    ax.text(50, 56, "Step 4 - Filter and judge", ha="center", fontsize=7.8, fontweight="bold", family=FONT)
    ax.text(50, 50, "crop on the state list?\nconfidence 0.40 or more?", ha="center", va="top", fontsize=6.6, family=FONT, linespacing=1.4)
    label(ax, 50, 29.5, "yes: good fit or maybe")
    step(12, 15, 5, "Explain", "Gemini writes a short answer in\nTelugu, Hindi or English; no doses", "green")
    box(ax, 40, 0, 20, 8, "Farmer acts", "", "green", fs=7, r=3)
    arrow(ax, (50, 125.5), (50, 116)); arrow(ax, (50, 99.5), (50, 91)); arrow(ax, (50, 75.5), (50, 70))
    arrow(ax, (50, 34), (50, 27)); arrow(ax, (50, 11.5), (50, 8))
    arrow(ax, (82, 52), (94, 52), dashed=True)
    ax.add_patch(Rectangle((84, 14), 0.01, 0.01, fc="none"))
    ax.plot([94, 94], [52, 19.5], color="#333", lw=1.0, ls=(0, (3, 2)))
    arrow(ax, (94, 19.5), (82, 19.5), dashed=True)
    label(ax, 90.5, 45, "not sure:\nsay so and\nrefer to the\nofficer", fc="#d5e8d4", fs=6)
    save(fig, "fig_approach")


# ---------- Figure 4.3: sequence of one request ----------
def sequence():
    fig, ax = canvas(7.2, 3.6, 100, 50)
    names = [("Farmer", 8), ("Browser", 28), ("FastAPI", 50), ("Open-Meteo", 72), ("Gemini", 92)]
    for n, x in names:
        box(ax, x - 7, 44, 14, 5, n, "", "blue", fs=7)
        ax.plot([x, x], [44, 4], color="#999", lw=0.8, ls=(0, (3, 3)))
    msgs = [(8, 28, 40, "1 Pick district, season, water, soil", False), (28, 50, 36.5, "2 GET /weather (lat, lon, season)", False),
            (50, 72, 33, "3 Five seasons fetched in parallel", False), (72, 50, 29.5, "4 Season means", True),
            (50, 28, 26, "5 Weather card (values, years)", True), (28, 50, 22.5, "6 POST /predict (7 values, region)", False),
            (50, 28, 19, "7 Ranked crops + verdict words", True), (28, 50, 15.5, "8 POST /explain (language)", False),
            (50, 92, 12, "9 Prompt: model output only + safety rule", False), (92, 28, 8.5, "10 Advice streamed to the page", True)]
    for x1, x2, y, t, d in msgs:
        arrow(ax, (x1, y), (x2, y), dashed=d, lw=0.9)
        ax.text((x1 + x2) / 2, y + 1.2, t, ha="center", fontsize=5.8, family=FONT)
    save(fig, "fig_sequence")


# ---------- Figure 4.4: data and model files ----------
def datafiles():
    fig, ax = canvas(6.4, 4.6, 100, 72)
    box(ax, 3, 55, 28, 13, "Kaggle crop data", "2,200 rows, 22 crops,\n7 inputs", "blue", fs=7.6)
    box(ax, 38, 55, 28, 13, "ml/train.py\nml/robust_eval.py", "", "orange", fs=7.2, title_bold=False)
    box(ax, 72, 55, 25, 13, "crop_model.joblib", "Random Forest, 23 MB", "green", fs=7.4)
    arrow(ax, (31, 61.5), (38, 61.5)); arrow(ax, (66, 61.5), (72, 61.5))
    box(ax, 38, 36, 28, 13, "ml/derive_artifacts.py", "", "orange", fs=7.2, title_bold=False)
    arrow(ax, (17, 55), (17, 42.5)); ax.plot([17, 38], [42.5, 42.5], color="#333", lw=1.0); arrow(ax, (30, 42.5), (38, 42.5))
    box(ax, 72, 40, 25, 10, "soil_map.json", "words to N, P, K, pH", "green", fs=7.2)
    box(ax, 72, 27, 25, 10, "crop_profiles.json", "usual range per crop", "green", fs=7.2)
    arrow(ax, (66, 44), (72, 45)); arrow(ax, (66, 40), (72, 32))
    box(ax, 3, 24, 28, 13, "Government pages and\npublic sources", "reviewed by hand", "yellow", fs=7.0)
    box(ax, 38, 12, 28, 10, "ml/build_districts.py", "", "orange", fs=7.2, title_bold=False)
    arrow(ax, (17, 24), (17, 17)); arrow(ax, (17, 17), (38, 17))
    box(ax, 72, 14, 25, 10, "districts.json", "TG 33, AP 28, KA 31", "green", fs=7.2)
    arrow(ax, (66, 17), (72, 18))
    box(ax, 3, 3, 28, 10, "region_crops.json", "starter crop lists, 3 states", "green", fs=7.2)
    box(ax, 38, 0.5, 59, 8, "Loaded once when the FastAPI service starts", "", "grey", fs=7.2)
    arrow(ax, (85, 14), (85, 8.5)); arrow(ax, (31, 6), (38, 5))
    save(fig, "fig_datafiles")


# ---------- Figure 7.1: deployment pipeline ----------
def deployment():
    fig, ax = canvas(4.6, 6.0, 100, 130)
    cx = 41
    box(ax, 13, 112, 56, 14, "Developer laptop", "tests run, Docker image built", "blue", fs=7.6)
    label(ax, cx, 105.5, "git push")
    ax.add_patch(Rectangle((15, 83), 52, 9, fc=COL["blue"][0], ec="none"))
    ax.plot([15, 15], [83, 92], color=COL["blue"][1], lw=0.9); ax.plot([67, 67], [83, 92], color=COL["blue"][1], lw=0.9)
    ax.add_patch(Ellipse((cx, 83), 52, 7, fc=COL["blue"][0], ec=COL["blue"][1], lw=0.9))
    ax.add_patch(Ellipse((cx, 92), 52, 7, fc=COL["blue"][0], ec=COL["blue"][1], lw=0.9))
    ax.text(cx, 87.5, "GitHub (private repository)", ha="center", fontsize=7.2, fontweight="bold", family=FONT)
    arrow(ax, (cx, 112), (cx, 96))
    label(ax, cx, 74, "Blueprint: render.yaml")
    arrow(ax, (cx, 79), (cx, 69))
    box(ax, 12, 50, 58, 18, "Render build", "builds the Dockerfile;\nfree plan, Singapore region", "green", fs=7.6)
    ax.add_patch(Polygon([(75, 40), (99, 40), (96, 31), (72, 31)], closed=True, fc=COL["yellow"][0], ec=COL["yellow"][1], lw=0.9))
    ax.text(86, 35.5, "Secrets as Render\nsettings: Gemini key", ha="center", va="center", fontsize=5.6, family=FONT)
    arrow(ax, (cx, 50), (cx, 40))
    arrow(ax, (74, 34), (70, 32.5), dashed=True)
    box(ax, 12, 22, 58, 18, "Live web service", "HTTPS, health check /health,\nsleeps when idle", "green", fs=7.6)
    arrow(ax, (26, 22), (21, 11)); arrow(ax, (56, 22), (66, 11))
    box(ax, 6, 0, 30, 11, "Open-Meteo", "weather", "purple", fs=7)
    box(ax, 50, 0, 32, 11, "Google Gemini", "advice", "purple", fs=7)
    save(fig, "fig_deploy")


if __name__ == "__main__":
    timeline(); architecture(); approach(); sequence(); datafiles(); deployment()
    print("figures written")
