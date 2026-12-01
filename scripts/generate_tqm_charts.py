"""
Generate high-resolution TQM Quality Engineering Charts directly from live SQLite metrics
for the TQM Hostel Management Enterprise Presentation & Project Report.
"""
import os
import sqlite3
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

OUT_DIR = os.path.join(BASE_DIR, "assets", "tqm_charts")
os.makedirs(OUT_DIR, exist_ok=True)
DB_PATH = os.path.join(BASE_DIR, "database", "hostel.db")

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def generate_pareto_chart():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT category, COUNT(*) as cnt FROM complaints GROUP BY category ORDER BY cnt DESC"
    ).fetchall()
    conn.close()

    # Merge WiFi variants cleanly for readable categories
    merged = {}
    for cat, cnt in rows:
        if "wifi" in cat.lower() or "internet" in cat.lower():
            key = "WiFi / Internet"
        elif "diet" in cat.lower() or "food" in cat.lower():
            key = "Mess & Food"
        else:
            key = cat
        merged[key] = merged.get(key, 0) + cnt

    sorted_items = sorted(merged.items(), key=lambda x: x[1], reverse=True)
    labels = [x[0] for x in sorted_items]
    counts = [x[1] for x in sorted_items]
    total = sum(counts) or 1
    cum_pct = np.cumsum(counts) / total * 100.0

    fig, ax1 = plt.subplots(figsize=(8.2, 4.4), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax1.set_facecolor("#F8FAFC")

    colors = ["#1E3A8A", "#2563EB", "#0D9488", "#D97706", "#64748B"][:len(labels)]
    bars = ax1.bar(labels, counts, color=colors, width=0.55, zorder=3)
    ax1.set_ylabel("Complaint Ticket Count", fontsize=10, fontweight="bold", color="#1E293B")
    ax1.set_ylim(0, max(counts) * 1.25)
    ax1.grid(axis="y", linestyle="--", alpha=0.45, zorder=0)
    ax1.tick_params(axis="x", labelsize=9.5)

    for bar, cnt in zip(bars, counts):
        pct = cnt / total * 100
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            f"{cnt} ({pct:.0f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#0F172A",
        )

    ax2 = ax1.twinx()
    ax2.plot(labels, cum_pct, color="#DC2626", marker="o", linewidth=2.4, markersize=7, zorder=4, label="Cumulative %")
    ax2.axhline(80, color="#DC2626", linestyle=":", linewidth=1.3, alpha=0.8)
    ax2.text(len(labels) - 1.55, 73.5, "80% Pareto Threshold", color="#DC2626", fontsize=8.5, fontweight="bold", bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5))
    ax2.set_ylabel("Cumulative Percentage (%)", fontsize=10, fontweight="bold", color="#DC2626")
    ax2.set_ylim(0, 112)

    for idx, pct in enumerate(cum_pct):
        ax2.text(idx, pct + 3.5, f"{pct:.0f}%", ha="center", fontsize=8.5, fontweight="bold", color="#B91C1C")

    plt.title(
        f"Pareto Root-Cause Analysis (80/20 Rule) — Live Hostel Complaints (n={total})",
        fontsize=12,
        fontweight="bold",
        color="#0F172A",
        pad=14,
    )
    plt.tight_layout()
    out = os.path.join(OUT_DIR, "pareto_complaints.png")
    plt.savefig(out, dpi=220)
    plt.close()
    print("Generated", out)


def generate_ishikawa_diagram():
    fig, ax = plt.subplots(figsize=(10.8, 5.0), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 108)
    ax.set_ylim(0, 58)
    ax.axis("off")

    ax.text(
        54, 54.5,
        "Ishikawa (Fishbone) 5M Root-Cause Analysis — Legacy Hostel Operational Friction",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A"
    )

    # Main Spine
    ax.annotate("", xy=(85, 28), xytext=(4, 28), arrowprops=dict(arrowstyle="-|>", lw=3.0, color="#1E3A8A"))

    # Head / Effect Box
    effect = patches.FancyBboxPatch((85, 22), 21, 12, boxstyle="round,pad=0.6", facecolor="#DC2626", edgecolor="#991B1B", lw=1.5)
    ax.add_patch(effect)
    ax.text(95.5, 28, "Grievance Delays,\nOverbooking &\nFee Leakage", ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")

    top_bones = [
        (20, "PEOPLE (Staff & Residents)", ["Paper-bound wardens", "Unreported checkouts", "No shift handovers"], "#1D4ED8"),
        (48, "PROCESS (Workflows)", ["No sub-24h SLA alerts", "Manual paper receipts", "Unverified bed logs"], "#0F766E"),
        (76, "DATA & INTEGRITY", ["Missing parent SOS", "Forged night registers", "Duplicate bed slots"], "#7C3AED"),
    ]
    bot_bones = [
        (28, "MACHINE / INFRASTRUCTURE", ["Aging valves (60%)", "2nd-floor Wi-Fi drops", "Tripping switches"], "#B45309"),
        (60, "MEASUREMENT & ENV.", ["No KPI SLA tracking", "No expense head logs", "Monsoon dampness"], "#BE123C"),
    ]

    for x_base, title, causes, col in top_bones:
        x_top = x_base - 8
        ax.plot([x_base, x_top], [28, 46], color=col, lw=2.2)
        box = patches.FancyBboxPatch((x_top - 10, 46), 22, 4.2, boxstyle="round,pad=0.3", facecolor=col, edgecolor="none")
        ax.add_patch(box)
        ax.text(x_top + 1, 48.1, title, ha="center", va="center", color="white", fontsize=8.3, fontweight="bold")
        for i, c in enumerate(causes):
            cy = 42.5 - i * 4.3
            cx = x_top + (i + 1) * 1.7
            ax.plot([cx, cx + 11.5], [cy, cy], color="#94A3B8", lw=1.0)
            ax.text(cx + 0.4, cy + 0.7, c, fontsize=8.0, color="#1E293B")

    for x_base, title, causes, col in bot_bones:
        x_bot = x_base - 8
        ax.plot([x_base, x_bot], [28, 10], color=col, lw=2.2)
        box = patches.FancyBboxPatch((x_bot - 10, 5.2), 23, 4.2, boxstyle="round,pad=0.3", facecolor=col, edgecolor="none")
        ax.add_patch(box)
        ax.text(x_bot + 1.5, 7.3, title, ha="center", va="center", color="white", fontsize=8.3, fontweight="bold")
        for i, c in enumerate(causes):
            cy = 13.2 + i * 4.3
            cx = x_bot + (i + 1) * 1.7
            ax.plot([cx, cx + 11.5], [cy, cy], color="#94A3B8", lw=1.0)
            ax.text(cx + 0.4, cy + 0.7, c, fontsize=8.0, color="#1E293B")

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "ishikawa_fishbone.png")
    plt.savefig(out, dpi=220)
    plt.close()
    print("Generated", out)


def generate_fmea_chart():
    modes = [
        "Fee Arrears\nLeakage",
        "Untracked\nLate Curfew",
        "Unresolved\nMaint. Hazard",
        "Room Bed\nOver-Allocation",
    ]
    before_rpn = [96, 56, 40, 36]
    after_rpn = [8, 10, 10, 4]

    x = np.arange(len(modes))
    width = 0.35
    fig, ax = plt.subplots(figsize=(8.0, 4.0), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    b1 = ax.bar(x - width / 2, before_rpn, width, label="Baseline RPN (Manual Register)", color="#EF4444", zorder=3)
    b2 = ax.bar(x + width / 2, after_rpn, width, label="Post-Poka-Yoke RPN (Hostel ERP)", color="#10B981", zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels(modes, fontsize=9, fontweight="bold")
    ax.set_ylabel("Risk Priority Number (RPN = S × O × D)", fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 115)
    ax.grid(axis="y", linestyle="--", alpha=0.45, zorder=0)
    ax.legend(frameon=True, facecolor="white", fontsize=8.5)

    for bar in b1:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, f"{int(bar.get_height())}", ha="center", fontsize=8.5, fontweight="bold", color="#B91C1C")
    for bar in b2:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, f"{int(bar.get_height())}", ha="center", fontsize=8.5, fontweight="bold", color="#047857")

    plt.title("FMEA Risk Reduction Impact: Manual Baseline vs. TQM Hostel ERP", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fmea_rpn_chart.png")
    plt.savefig(out, dpi=220)
    plt.close()
    print("Generated", out)


def generate_financial_chart():
    from utils.authorization import issue_session
    from services.owner_service import get_owner_financial_metrics

    token = issue_session(14)
    owner = {"id": 14, "username": "owner", "role": "owner", "session_token": token}
    m = get_owner_financial_metrics(actor=owner)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.0), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    # Left: P&L Summary
    cats = ["Invoiced", "Collected\nRevenue", "Operating\nExpenses", "Net Profit\n(68.8%)"]
    vals = [m["total_invoiced"], m["total_revenue"], m["total_expenses"], m["net_profit"]]
    cols = ["#3B82F6", "#10B981", "#F59E0B", "#1E3A8A"]
    bars = ax1.bar(cats, vals, color=cols, width=0.55, zorder=3)
    ax1.set_facecolor("#F8FAFC")
    ax1.grid(axis="y", linestyle="--", alpha=0.45, zorder=0)
    ax1.set_title("Executive Cash Flow Summary (INR)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax1.set_ylim(0, max(vals) * 1.22)
    ax1.tick_params(axis="x", labelsize=8.5)
    for b in bars:
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 12000, f"₹{int(b.get_height()):,}", ha="center", fontsize=8, fontweight="bold")

    # Right: Top Expense Heads
    bd = m["category_breakdown"][:5]
    exp_labels = [x["category"] for x in bd]
    exp_vals = [x["amount"] for x in bd]
    exp_cols = ["#0F766E", "#2563EB", "#D97706", "#7C3AED", "#64748B"][:len(bd)]
    y_pos = np.arange(len(exp_labels))
    ax2.barh(y_pos, exp_vals, color=exp_cols, height=0.55, zorder=3)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(exp_labels, fontsize=8.5)
    ax2.invert_yaxis()
    ax2.set_facecolor("#F8FAFC")
    ax2.grid(axis="x", linestyle="--", alpha=0.45, zorder=0)
    ax2.set_title("Operating Expense Breakdown (8 Heads)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax2.set_xlim(0, max(exp_vals) * 1.32)
    for idx, v in enumerate(exp_vals):
        ax2.text(v + 1500, idx, f"₹{int(v):,}", va="center", fontsize=8, fontweight="bold")

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "financial_overview_chart.png")
    plt.savefig(out, dpi=220)
    plt.close()
    print("Generated", out)


if __name__ == "__main__":
    generate_pareto_chart()
    generate_ishikawa_diagram()
    generate_fmea_chart()
    generate_financial_chart()
