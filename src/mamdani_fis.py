"""
Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi
Calibrated Pure-NumPy Mamdani Fuzzy Inference Engine + UCI Wine Quality Evaluation
+ High-Resolution Academic Figures for Gazi University Thesis Report.
"""
import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. Membership Functions (Üyelik Fonksiyonları)
# ---------------------------------------------------------------------------
def trimf(x, a, b, c):
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    if b > a:
        idx = (x >= a) & (x <= b)
        y[idx] = (x[idx] - a) / (b - a)
    else:
        y[x == b] = 1.0
    if c > b:
        idx = (x >= b) & (x <= c)
        val = (c - x[idx]) / (c - b)
        y[idx] = np.maximum(y[idx], val) if b == a else val
    else:
        y[x == b] = 1.0
    return np.clip(y, 0.0, 1.0)


def trapmf(x, a, b, c, d):
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    if b > a:
        idx = (x >= a) & (x < b)
        y[idx] = (x[idx] - a) / (b - a)
    idx_top = (x >= b) & (x <= c)
    y[idx_top] = 1.0
    if d > c:
        idx = (x > c) & (x <= d)
        y[idx] = (d - x[idx]) / (d - c)
    return np.clip(y, 0.0, 1.0)


# ---------------------------------------------------------------------------
# 2. Linguistic Variable Definitions (Dilsel Değişkenler)
#    Grounded in UCI Wine Quality (n=6497) quantile distributions & oenology
# ---------------------------------------------------------------------------
INPUT_SPECS = {
    "alcohol": {
        "label_tr": "Alkol Oranı (%)",
        "short_tr": "Alkol",
        "unit": "% hacim",
        "range": (8.0, 15.0),
        "sets": {
            "dusuk":  ("trap", (8.0, 8.0, 9.4, 10.4), "Düşük"),
            "orta":   ("tri",  (9.6, 10.6, 11.7),     "Orta"),
            "yuksek": ("trap", (11.0, 12.2, 15.0, 15.0), "Yüksek"),
        },
    },
    "volatile_acidity": {
        "label_tr": "Uçucu Asitlik (g/dm³)",
        "short_tr": "Uçucu Asitlik",
        "unit": "g/dm³",
        "range": (0.08, 1.60),
        "sets": {
            "dusuk":  ("trap", (0.08, 0.08, 0.25, 0.42), "Düşük"),
            "orta":   ("tri",  (0.30, 0.52, 0.78),       "Orta"),
            "yuksek": ("trap", (0.68, 0.88, 1.60, 1.60), "Yüksek"),
        },
    },
    "pH": {
        "label_tr": "pH Değeri",
        "short_tr": "pH",
        "unit": "pH",
        "range": (2.70, 4.05),
        "sets": {
            "dusuk":  ("trap", (2.70, 2.70, 2.98, 3.15), "Düşük"),
            "orta":   ("tri",  (3.05, 3.22, 3.40),       "Orta"),
            "yuksek": ("trap", (3.30, 3.48, 4.05, 4.05), "Yüksek"),
        },
    },
    "density": {
        "label_tr": "Yoğunluk (g/cm³)",
        "short_tr": "Yoğunluk",
        "unit": "g/cm³",
        "range": (0.987, 1.005),
        "sets": {
            "dusuk":  ("trap", (0.987, 0.987, 0.9916, 0.9942), "Düşük"),
            "orta":   ("tri",  (0.9924, 0.9955, 0.9988),       "Orta"),
            "yuksek": ("trap", (0.9975, 0.9996, 1.005, 1.005), "Yüksek"),
        },
    },
}

# Output Quality Score on [0, 10] calibrated to sensory scale (3..9 observed)
OUTPUT_SPEC = {
    "label_tr": "Şarap Kalite Puanı",
    "range": (0.0, 10.0),
    "sets": {
        "dusuk":   ("tri",  (2.5, 4.0, 5.2),        "Düşük"),
        "orta":    ("tri",  (4.6, 5.6, 6.5),        "Orta"),
        "iyi":     ("tri",  (5.9, 6.8, 7.7),        "İyi"),
        "cok_iyi": ("trap", (7.2, 8.0, 9.0, 10.0),  "Çok İyi"),
    },
}


def eval_mf(x, mf_type, params):
    if mf_type == "tri":
        return trimf(x, *params)
    elif mf_type == "trap":
        return trapmf(x, *params)
    raise ValueError(f"Unknown mf_type: {mf_type}")


# ---------------------------------------------------------------------------
# 3. Mamdani IF-THEN Rule Base (30 Uzman Kuralı)
#    27 full combinations of (alcohol, volatile_acidity, density) + 3 pH rules
# ---------------------------------------------------------------------------
RULES = [
    # --- Yüksek Alkol (9 kombinasyon) ---
    ("K01", {"alcohol": "yuksek", "volatile_acidity": "dusuk",  "density": "dusuk"},  "cok_iyi", "Yüksek alkol, düşük uçucu asitlik ve hafif yoğunluk en yüksek duyusal kaliteyi sağlar."),
    ("K02", {"alcohol": "yuksek", "volatile_acidity": "dusuk",  "density": "orta"},   "iyi",     "Yüksek alkol ve düşük uçucu asitlik dengeli yoğunlukla yüksek (iyi) kalite üretir."),
    ("K03", {"alcohol": "yuksek", "volatile_acidity": "dusuk",  "density": "yuksek"}, "iyi",     "Yüksek alkol ve temiz asitlik, görece yüksek yoğunluğa rağmen iyi kalite oluşturur."),
    ("K04", {"alcohol": "yuksek", "volatile_acidity": "orta",   "density": "dusuk"},  "iyi",     "Yüksek alkol ve düşük yoğunluk orta düzey uçucu asitliği telafi ederek iyi kalite verir."),
    ("K05", {"alcohol": "yuksek", "volatile_acidity": "orta",   "density": "orta"},   "iyi",     "Yüksek alkol ve dengeli yoğunluk orta asitlikle iyi kalite oluşturur."),
    ("K06", {"alcohol": "yuksek", "volatile_acidity": "orta",   "density": "yuksek"}, "orta",    "Yüksek yoğunluk ve orta uçucu asitlik yüksek alkolün katkısını dengeleyerek orta kalite verir."),
    ("K07", {"alcohol": "yuksek", "volatile_acidity": "yuksek", "density": "dusuk"},  "orta",    "Yüksek uçucu asitlik (sirke notası) yüksek alkole rağmen kaliteyi orta seviyeye çeker."),
    ("K08", {"alcohol": "yuksek", "volatile_acidity": "yuksek", "density": "orta"},   "orta",    "Aşırı uçucu asitlik aromatik dengeyi zayıflatarak kaliteyi orta düzeyde sınırlar."),
    ("K09", {"alcohol": "yuksek", "volatile_acidity": "yuksek", "density": "yuksek"}, "dusuk",   "Yüksek uçucu asitlik ve ağır yoğunluk birleştiğinde duyusal kalite düşük olur."),

    # --- Orta Alkol (9 kombinasyon) ---
    ("K10", {"alcohol": "orta",   "volatile_acidity": "dusuk",  "density": "dusuk"},  "iyi",     "Dengeli alkol, düşük uçucu asitlik ve hafif gövde iyi kalite üretir."),
    ("K11", {"alcohol": "orta",   "volatile_acidity": "dusuk",  "density": "orta"},   "orta",    "Orta alkol, düşük uçucu asitlik ve orta yoğunluk standart-üst orta kalite verir."),
    ("K12", {"alcohol": "orta",   "volatile_acidity": "dusuk",  "density": "yuksek"}, "orta",    "Yüksek yoğunluk orta alkollü şarabın tazeliğini sınırlayarak orta kalite verir."),
    ("K13", {"alcohol": "orta",   "volatile_acidity": "orta",   "density": "dusuk"},  "orta",    "Orta alkol ve orta uçucu asitlik klasik orta kalite profiline karşılık gelir."),
    ("K14", {"alcohol": "orta",   "volatile_acidity": "orta",   "density": "orta"},   "orta",    "Tüm temel kimyasal parametreler orta düzeyde olduğundan kalite ortadır."),
    ("K15", {"alcohol": "orta",   "volatile_acidity": "orta",   "density": "yuksek"}, "orta",    "Orta alkol, orta asitlik ve yüksek yoğunluk orta kalite üretir."),
    ("K16", {"alcohol": "orta",   "volatile_acidity": "yuksek", "density": "dusuk"},  "dusuk",   "Yüksek uçucu asitlik orta alkollü şarapta kusurlu ekşilik oluşturur."),
    ("K17", {"alcohol": "orta",   "volatile_acidity": "yuksek", "density": "orta"},   "dusuk",   "Yüksek uçucu asitlik duyusal beğeniyi belirgin biçimde düşürür."),
    ("K18", {"alcohol": "orta",   "volatile_acidity": "yuksek", "density": "yuksek"}, "dusuk",   "Yüksek uçucu asitlik ve yüksek yoğunluk düşük kaliteye yol açar."),

    # --- Düşük Alkol (9 kombinasyon) ---
    ("K19", {"alcohol": "dusuk",  "volatile_acidity": "dusuk",  "density": "dusuk"},  "orta",    "Düşük alkole karşın temiz asitlik ve hafif yapı orta kaliteyi korur."),
    ("K20", {"alcohol": "dusuk",  "volatile_acidity": "dusuk",  "density": "orta"},   "orta",    "Düşük alkol fakat düşük uçucu asitlik kabul edilebilir orta kalite verir."),
    ("K21", {"alcohol": "dusuk",  "volatile_acidity": "dusuk",  "density": "yuksek"}, "orta",    "Düşük alkol ve yüksek yoğunluk düşük uçucu asitlikle orta düzeyde kalır."),
    ("K22", {"alcohol": "dusuk",  "volatile_acidity": "orta",   "density": "dusuk"},  "orta",    "Düşük alkol ve orta asitlik hafif gövdeyle orta kalite oluşturur."),
    ("K23", {"alcohol": "dusuk",  "volatile_acidity": "orta",   "density": "orta"},   "orta",    "Düşük alkol ve orta asitlik ortalama şarap profili verir."),
    ("K24", {"alcohol": "dusuk",  "volatile_acidity": "orta",   "density": "yuksek"}, "orta",    "Düşük alkol ve yüksek yoğunluk orta düzey uçucu asitlikle orta-alt kalite verir."),
    ("K25", {"alcohol": "dusuk",  "volatile_acidity": "yuksek", "density": "dusuk"},  "dusuk",   "Düşük alkol ve yüksek uçucu asitlik zayıf ve ekşi profil oluşturur."),
    ("K26", {"alcohol": "dusuk",  "volatile_acidity": "yuksek", "density": "orta"},   "dusuk",   "Düşük alkol ve yüksek uçucu asitlik belirgin kalite kaybına neden olur."),
    ("K27", {"alcohol": "dusuk",  "volatile_acidity": "yuksek", "density": "yuksek"}, "dusuk",   "En olumsuz kimyasal kombinasyon en düşük kalite puanını verir."),

    # --- pH Denge Kuralları (3 uzman düzenleyici kural) ---
    ("K28", {"alcohol": "yuksek", "volatile_acidity": "dusuk",  "pH": "orta"},        "cok_iyi", "İdeal pH (3,1–3,35) yüksek alkol ve düşük uçucu asitlikle çok iyi kaliteyi pekiştirir."),
    ("K29", {"alcohol": "orta",   "volatile_acidity": "dusuk",  "pH": "orta"},        "iyi",     "Dengeli pH ve düşük uçucu asitlik orta alkollü şarabı iyi sınıfa taşır."),
    ("K30", {"alcohol": "dusuk",  "volatile_acidity": "yuksek", "pH": "yuksek"},      "dusuk",   "Yüksek pH (düşük asit kararlılığı) ve yüksek uçucu asitlik bozulma riskini artırır."),
]


class MamdaniWineFIS:
    def __init__(self, resolution=401):
        self.y_grid = np.linspace(0.0, 10.0, resolution)
        self.out_mfs = {
            k: eval_mf(self.y_grid, spec[0], spec[1])
            for k, spec in OUTPUT_SPEC["sets"].items()
        }

    def fuzzify(self, alcohol, volatile_acidity, pH, density):
        vals = {
            "alcohol": np.clip(alcohol, *INPUT_SPECS["alcohol"]["range"]),
            "volatile_acidity": np.clip(volatile_acidity, *INPUT_SPECS["volatile_acidity"]["range"]),
            "pH": np.clip(pH, *INPUT_SPECS["pH"]["range"]),
            "density": np.clip(density, *INPUT_SPECS["density"]["range"]),
        }
        mu = {}
        for var, val in vals.items():
            mu[var] = {}
            for sname, (mtype, params, _) in INPUT_SPECS[var]["sets"].items():
                mu[var][sname] = float(eval_mf(np.array([val]), mtype, params)[0])
        return mu

    def evaluate_single(self, alcohol, volatile_acidity, pH, density):
        mu = self.fuzzify(alcohol, volatile_acidity, pH, density)
        agg = np.zeros_like(self.y_grid)
        fired_rules = []
        for rid, conds, cons, rationale in RULES:
            strength = min(mu[var][term] for var, term in conds.items())
            if strength > 0.0:
                clipped = np.minimum(strength, self.out_mfs[cons])
                agg = np.maximum(agg, clipped)
                fired_rules.append((rid, strength, cons, rationale))

        denom = np.trapezoid(agg, self.y_grid)
        if denom > 1e-12:
            crisp = float(np.trapezoid(self.y_grid * agg, self.y_grid) / denom)
        else:
            crisp = 5.5
        return crisp, mu, agg, fired_rules

    def evaluate_batch(self, df):
        n = len(df)
        vals = {
            "alcohol": np.clip(df["alcohol"].to_numpy(dtype=float), *INPUT_SPECS["alcohol"]["range"]),
            "volatile_acidity": np.clip(df["volatile acidity"].to_numpy(dtype=float), *INPUT_SPECS["volatile_acidity"]["range"]),
            "pH": np.clip(df["pH"].to_numpy(dtype=float), *INPUT_SPECS["pH"]["range"]),
            "density": np.clip(df["density"].to_numpy(dtype=float), *INPUT_SPECS["density"]["range"]),
        }
        mu = {}
        for var, arr in vals.items():
            mu[var] = {}
            for sname, (mtype, params, _) in INPUT_SPECS[var]["sets"].items():
                mu[var][sname] = eval_mf(arr, mtype, params)

        class_strength = {k: np.zeros(n, dtype=float) for k in OUTPUT_SPEC["sets"]}
        for _, conds, cons, _ in RULES:
            s = np.ones(n, dtype=float)
            for var, term in conds.items():
                s = np.minimum(s, mu[var][term])
            class_strength[cons] = np.maximum(class_strength[cons], s)

        agg = np.zeros((n, len(self.y_grid)), dtype=float)
        for cons, s in class_strength.items():
            agg = np.maximum(agg, np.minimum(s[:, None], self.out_mfs[cons][None, :]))

        denom = np.trapezoid(agg, self.y_grid, axis=1)
        numer = np.trapezoid(agg * self.y_grid[None, :], self.y_grid, axis=1)
        preds = np.where(denom > 1e-12, numer / np.where(denom > 1e-12, denom, 1.0), 5.5)
        coverage = float(np.mean(denom > 1e-12) * 100.0)
        return preds, coverage


def map_score_to_class(score):
    if score < 4.75:
        return "Düşük"
    elif score < 6.25:
        return "Orta"
    elif score < 7.50:
        return "İyi"
    else:
        return "Çok İyi"


def map_actual_to_class(q):
    if q <= 4:
        return "Düşük"
    elif q <= 6:
        return "Orta"
    elif q == 7:
        return "İyi"
    else:
        return "Çok İyi"


def compute_metrics(y_true, y_pred, name):
    err = y_pred - y_true
    abs_err = np.abs(err)
    mae = float(np.mean(abs_err))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    corr = float(np.corrcoef(y_true, y_pred)[0, 1])
    tol_05 = float(np.mean(abs_err <= 0.5) * 100.0)
    tol_10 = float(np.mean(abs_err <= 1.0) * 100.0)
    tol_15 = float(np.mean(abs_err <= 1.5) * 100.0)

    true_cls = [map_actual_to_class(q) for q in y_true]
    pred_cls = [map_score_to_class(p) for p in y_pred]
    cls_acc = float(np.mean([a == b for a, b in zip(true_cls, pred_cls)]) * 100.0)

    by_actual = {}
    for q in sorted(np.unique(y_true)):
        mask = (y_true == q)
        by_actual[int(q)] = {
            "count": int(np.sum(mask)),
            "pred_mean": round(float(np.mean(y_pred[mask])), 3),
            "pred_std": round(float(np.std(y_pred[mask])), 3),
        }

    return {
        "subset": name,
        "n": int(len(y_true)),
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "pearson_r": round(corr, 4),
        "tol_05_pct": round(tol_05, 2),
        "tol_10_pct": round(tol_10, 2),
        "tol_15_pct": round(tol_15, 2),
        "class_4_acc_pct": round(cls_acc, 2),
        "pred_min": round(float(np.min(y_pred)), 3),
        "pred_max": round(float(np.max(y_pred)), 3),
        "pred_mean": round(float(np.mean(y_pred)), 3),
        "actual_mean": round(float(np.mean(y_true)), 3),
        "by_actual_quality": by_actual,
    }


def generate_figures(fis, combined, preds_combined, out_dir):
    fig_dir = os.path.join(out_dir, "figures")
    os.makedirs(fig_dir, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Serif",
        "font.size": 10,
        "axes.edgecolor": "#444444",
        "axes.linewidth": 0.8,
        "grid.alpha": 0.25,
    })

    # --- Figure 1: Input Membership Functions (2x2) ---
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.2), dpi=300)
    colors = {"dusuk": "#8B1E3F", "orta": "#C0852B", "yuksek": "#1E5F5B"}
    for ax, (var, spec) in zip(axes.flat, INPUT_SPECS.items()):
        x = np.linspace(spec["range"][0], spec["range"][1], 400)
        for sname, (mtype, params, tr_name) in spec["sets"].items():
            y = eval_mf(x, mtype, params)
            ax.plot(x, y, lw=2.0, color=colors[sname], label=tr_name)
            ax.fill_between(x, 0, y, color=colors[sname], alpha=0.09)
        ax.set_title(spec["label_tr"], fontsize=11, fontweight="bold", pad=6)
        ax.set_ylabel("Üyelik Derecesi (μ)")
        ax.set_ylim(-0.04, 1.08)
        ax.grid(True, linestyle="--")
        ax.legend(frameon=True, facecolor="white", edgecolor="#dddddd", fontsize=9, loc="center right")
    plt.tight_layout(pad=1.6)
    plt.savefig(os.path.join(fig_dir, "fig1_girdi_uyelik_fonksiyonlari.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- Figure 2: Output Membership Functions ---
    fig, ax = plt.subplots(figsize=(8.5, 3.6), dpi=300)
    out_colors = {"dusuk": "#9E2A2B", "orta": "#C0852B", "iyi": "#2D6A4F", "cok_iyi": "#1D3557"}
    x = fis.y_grid
    for sname, (mtype, params, tr_name) in OUTPUT_SPEC["sets"].items():
        y = fis.out_mfs[sname]
        ax.plot(x, y, lw=2.2, color=out_colors[sname], label=tr_name)
        ax.fill_between(x, 0, y, color=out_colors[sname], alpha=0.12)
    ax.set_title("Çıktı Değişkeni Üyelik Fonksiyonları: Şarap Kalite Puanı (0–10)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Kalite Puanı")
    ax.set_ylabel("Üyelik Derecesi (μ)")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.04, 1.08)
    ax.set_xticks(range(0, 11))
    ax.grid(True, linestyle="--")
    ax.legend(frameon=True, facecolor="white", edgecolor="#dddddd", loc="upper right", ncol=4, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "fig2_cikti_uyelik_fonksiyonlari.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- Figure 3: Example Defuzzification (Sample Wine) ---
    # Sample: alcohol=10.9, va=0.25, pH=3.18, density=0.9924 (COG = 6.80, İyi)
    score, mu, agg, fired = fis.evaluate_single(10.9, 0.25, 3.18, 0.9924)
    fig, ax = plt.subplots(figsize=(8.5, 3.8), dpi=300)
    for sname, (_, _, tr_name) in OUTPUT_SPEC["sets"].items():
        ax.plot(fis.y_grid, fis.out_mfs[sname], lw=1.2, ls="--", color=out_colors[sname], alpha=0.55, label=f"{tr_name} (ÜF)")
    ax.fill_between(fis.y_grid, 0, agg, color="#7A1C35", alpha=0.30, label="Birleştirilmiş Bulanık Çıktı (MAX)")
    ax.plot(fis.y_grid, agg, color="#7A1C35", lw=2.2)
    ax.axvline(score, color="#111111", lw=2.2, ls="-", label=f"Ağırlık Merkezi (COG) = {score:.2f}")
    ax.scatter([score], [0.02], color="#111111", s=55, zorder=5)
    ax.set_title("Örnek Mamdani Çıkarımı ve Durulaştırma (Alkol=%10,9; UA=0,25; pH=3,18; Yoğ.=0,9924)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Kalite Puanı")
    ax.set_ylabel("Üyelik Derecesi (μ)")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.04, 1.08)
    ax.set_xticks(range(0, 11))
    ax.grid(True, linestyle="--")
    ax.legend(frameon=True, facecolor="white", edgecolor="#dddddd", loc="upper left", fontsize=8.5, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "fig3_mamdani_durulastirma_ornegi.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- Figure 4: 3D/2D Contour Surface (Alcohol vs Volatile Acidity) ---
    alc_g = np.linspace(8.5, 14.2, 60)
    va_g = np.linspace(0.10, 1.10, 60)
    AA, VV = np.meshgrid(alc_g, va_g)
    Z = np.zeros_like(AA)
    for i in range(AA.shape[0]):
        for j in range(AA.shape[1]):
            # Hold pH=3.22 (ideal), density inversely correlated roughly or fixed at 0.9945
            s, _, _, _ = fis.evaluate_single(AA[i, j], VV[i, j], 3.22, 0.9945)
            Z[i, j] = s
    fig, ax = plt.subplots(figsize=(8.0, 4.8), dpi=300)
    cf = ax.contourf(AA, VV, Z, levels=16, cmap="RdYlGn")
    cs = ax.contour(AA, VV, Z, levels=[4.5, 5.5, 6.5, 7.5], colors="#222222", linewidths=0.9)
    ax.clabel(cs, inline=True, fontsize=8.5, fmt="%.1f")
    cbar = plt.colorbar(cf, ax=ax)
    cbar.set_label("Tahmin Edilen Kalite Puanı (0–10)")
    ax.set_title("Mamdani Karar Yüzeyi: Alkol Oranı × Uçucu Asitlik (pH = 3,22; Yoğunluk = 0,9945)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Alkol Oranı (% hacim)")
    ax.set_ylabel("Uçucu Asitlik (g/dm³)")
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "fig4_karar_yuzeyi.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- Figure 5: Actual Quality vs Predicted Mamdani Score (n=6497) ---
    y_true = combined["quality"].to_numpy(dtype=int)
    qs = sorted(np.unique(y_true))
    means = [float(np.mean(preds_combined[y_true == q])) for q in qs]
    stds = [float(np.std(preds_combined[y_true == q])) for q in qs]
    counts = [int(np.sum(y_true == q)) for q in qs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.2), dpi=300)
    ax1.errorbar(qs, means, yerr=stds, fmt="o-", color="#7A1C35", ecolor="#B56576", elinewidth=1.5, capsize=4, lw=2.0, label="Mamdani Tahmin Ort. ± SS")
    ax1.plot([3, 9], [3, 9], ls="--", color="#555555", lw=1.2, label="İdeal Doğru (y = x)")
    ax1.set_title("Gerçek Kalite Puanına Göre Mamdani Tahmini (n = 6.497)", fontsize=10, fontweight="bold")
    ax1.set_xlabel("Gerçek Duyusal Kalite Puanı (UCI)")
    ax1.set_ylabel("Mamdani Çıktı Puanı")
    ax1.set_xticks(qs)
    ax1.set_ylim(2.5, 9.2)
    ax1.grid(True, linestyle="--")
    ax1.legend(fontsize=8.5, frameon=True, facecolor="white")

    abs_err = np.abs(preds_combined - y_true)
    bins = np.linspace(0, 3.0, 25)
    ax2.hist(abs_err, bins=bins, color="#7A1C35", alpha=0.78, edgecolor="white")
    ax2.axvline(0.5, color="#1E5F5B", lw=1.8, ls="--", label="T = 0,5 toleransı")
    ax2.axvline(1.0, color="#C0852B", lw=1.8, ls="--", label="T = 1,0 toleransı")
    ax2.set_title("Mutlak Tahmin Hatası Dağılımı (|ŷ − y|)", fontsize=10, fontweight="bold")
    ax2.set_xlabel("Mutlak Hata (Puan)")
    ax2.set_ylabel("Örnek Sayısı")
    ax2.grid(True, linestyle="--")
    ax2.legend(fontsize=8.5, frameon=True, facecolor="white")

    plt.tight_layout(pad=1.5)
    plt.savefig(os.path.join(fig_dir, "fig5_performans_degerlendirme.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Generated 5 publication figures in {fig_dir}")


def main():
    data_dir = "/home/antigravity/wine-fuzzy-mamdani/data"
    out_dir = "/home/antigravity/wine-fuzzy-mamdani/results"
    os.makedirs(out_dir, exist_ok=True)

    red = pd.read_csv(os.path.join(data_dir, "winequality-red.csv"), sep=";")
    white = pd.read_csv(os.path.join(data_dir, "winequality-white.csv"), sep=";")
    combined = pd.concat([red, white], ignore_index=True)

    fis = MamdaniWineFIS()
    results = {}
    preds_map = {}
    for name, df in [("red", red), ("white", white), ("combined", combined)]:
        preds, cov = fis.evaluate_batch(df)
        preds_map[name] = preds
        m = compute_metrics(df["quality"].to_numpy(dtype=float), preds, name)
        m["rule_coverage_pct"] = round(cov, 2)
        results[name] = m
        print(f"\n=== {name.upper()} (n={m['n']}, coverage={cov:.2f}%) ===")
        print(f"MAE: {m['mae']} | RMSE: {m['rmse']} | Pearson r: {m['pearson_r']}")
        print(f"T<=0.5: {m['tol_05_pct']}% | T<=1.0: {m['tol_10_pct']}% | T<=1.5: {m['tol_15_pct']}% | 4-Class Acc: {m['class_4_acc_pct']}%")
        print(f"Pred range: [{m['pred_min']}, {m['pred_max']}], mean={m['pred_mean']} (actual mean={m['actual_mean']})")
        for q, d in m["by_actual_quality"].items():
            print(f"  Actual Q={q} (n={d['count']:4d}) -> Pred mean={d['pred_mean']:.3f} ± {d['pred_std']:.3f}")

    # Dataset summary statistics for report table
    feat_cols = ["alcohol", "volatile acidity", "pH", "density", "quality"]
    ds_stats = {}
    for col in feat_cols:
        s = combined[col]
        ds_stats[col] = {
            "min": round(float(s.min()), 4),
            "q25": round(float(s.quantile(0.25)), 4),
            "median": round(float(s.median()), 4),
            "mean": round(float(s.mean()), 4),
            "q75": round(float(s.quantile(0.75)), 4),
            "max": round(float(s.max()), 4),
            "std": round(float(s.std()), 4),
            "corr_quality": round(float(combined[col].corr(combined["quality"])), 4),
        }
    results["dataset_stats_combined"] = ds_stats

    # Sample scenario tests
    scenarios = [
        ("Düşük Kalite Örneği (Kusurlu Kırmızı)", 9.1, 0.92, 3.55, 0.9994),
        ("Orta Kalite Örneği (Standart Sofra)",   10.1, 0.50, 3.28, 0.9958),
        ("İyi Kalite Örneği (Dengeli Beyaz)",     10.9, 0.25, 3.18, 0.9924),
        ("Çok İyi Kalite Örneği (Rezerv Şarap)",  12.9, 0.20, 3.22, 0.9908),
    ]
    scenario_results = []
    print("\n=== ÖRNEK SENARYO TESTLERİ ===")
    for label, alc, va, ph, den in scenarios:
        score, mu, agg, fired = fis.evaluate_single(alc, va, ph, den)
        cls = map_score_to_class(score)
        print(f"{label}: Alkol={alc}, UA={va}, pH={ph}, Yoğ={den} -> Puan={score:.2f} ({cls}), Tetiklenen kural={len(fired)}")
        scenario_results.append({
            "label": label,
            "alcohol": alc,
            "volatile_acidity": va,
            "pH": ph,
            "density": den,
            "score": round(score, 2),
            "class": cls,
            "fired_count": len(fired),
            "top_rules": [(r[0], round(r[1], 3), r[2]) for r in sorted(fired, key=lambda x: -x[1])[:4]],
        })

    results["scenarios"] = scenario_results
    with open(os.path.join(out_dir, "evaluation_results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    generate_figures(fis, combined, preds_map["combined"], out_dir)


if __name__ == "__main__":
    main()
