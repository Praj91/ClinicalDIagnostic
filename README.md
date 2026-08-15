# Clinical Diagnostic Lab Market Intelligence

**A Multi-Layer Machine Learning Framework for Diagnostic Lab Market Intelligence: A Public Data Approach**

Group 151 — Prajwal Paudel

## Overview

Diagnostic manufacturers run a "razor-blade" model: revenue comes from recurring reagent sales for proprietary analyzers. Predicting customer behavior (account expansion, churn, menu shifts) is critical for supply chain planning and sales targeting — but that usage data is normally internal and private.

This project builds that intelligence from **public CMS data instead**. Provider-level assay volumes are used to segment US laboratories, track "behavioral drift" that signals a change in clinical focus or business health, and forecast next-year testing volume. The same signals double as a fraud/anomaly screen relevant to CMS and Medicare.

## Data Sources

| Dataset | Contribution |
|---|---|
| **CMS Medicare Physician & Other Practitioners (MPOP)**, 2018–2023 | Core assay utilization matrix: 14,340 NPIs (labs) × 1,080 HCPCS codes (assays). 2018 used as baseline. |
| **NPPES / NPI Standard** (2005–2026) | Facility metadata — provider info, location, enumeration and deactivation dates. Loaded to SQL for lookup. |
| **CMS Clinical Laboratory Fee Schedule (CLFS)** | Quarterly HCPCS → Medicare payment amount. Used to decode assays and compute economic weight ("revenue at risk"). |

Sources: [MPOP](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-provider-and-service) · [NPI files](https://download.cms.gov/nppes/NPI_Files.html) · [CLFS](https://www.cms.gov/medicare/payment/fee-schedules/clinical-laboratory-fee-schedule-clfs)

## Pipeline

![Pipeline](newpipeline.pdf)

**Stage I — Data cleanup.** Filter MPOP to Independent Diagnostic Testing Facility, Clinical Laboratory, and Pathology provider types; keep HCPCS codes starting with `8` (pathology and laboratory procedures). Pivot long → NPI × HCPCS matrix. Fill zeros, drop zero-variance columns, `log1p` transform (values span 10× to 1e7), then `StandardScaler`. Result: **X ∈ ℝ^(14340 × 1080)**.

**Stage II — PCA.** Reduce multicollinearity in the sparse 1,080-dimension space. Top **267 eigenvectors capture 90% of variance**. Components resolve into latent service profiles (e.g. molecular testing vs. routine chemistry) as well as a volume axis.

**Stage III — Segmentation.** Multi-level KMeans, mimicking hierarchical clustering:

- *Level 1* separated 26 "whale" labs (Quest, LabCorp, BioReference, Clinical Pathology Labs) into 10 clusters, largely by volume.
- *Level 2* clustered the remaining 14,314 mid-volume labs, surfacing regional labs (TX, NY/NJ) and specialists.
- *Level 3* split the two large micro-lab clusters into 26 clusters, 14 of them single-lab "lone wolves" with distinct disease axes (Veracyte, GeneDx, Myriad, Invitae, Agendia, Spectracell, etc.).

**KMeans beat GMM** on partition uniformity — GMM put 62% of labs in one cluster and produced 14 singleton clusters, because the PCA-transformed distribution is heavy-tailed and density-based assignment collapses non-outliers together.

| Model | CV | H_norm |
|---|---|---|
| K-Means | 2.19 | 0.535 |
| GMM | 3.12 | 0.418 |

**Track A — Predictive modeling** (supervised, 2018–2022 → 2023 forecast).
**Track B — Behavioral categorization** (actual 2018–2023 drift).

## Drift Metrics

Four longitudinal metrics, each measured as a 2018→2023 slope:

- **Z-drift** — z-normalized distance of a lab's PCA position from its 2018 cluster centroid. Persistent positive = the lab is changing menu, volume, or both.
- **Volume drift** — raw total assay volume trend.
- **Cost drift** — cost-weighted position, `Lab_Cost_Level = P⃗ · C⃗`, where cost intensity `C_t = Loadings_2018ᵀ × Price_Vector_t`.
- **Cosine drift** — `1 − cos(θ)` between 2018 and year-*t* PCA weights. Pure menu-composition change, independent of volume.

Combining the four yields behavior categories: **Scale-Up**, **Upcoding/Unbundling**, **Strategic Pivot**, **Aggressive Outlier**, and **Stable/Contraction**.

## Key Results

**Market.** 1,377 distinct tests billed in 2018 → 1,518 by 2023. Test reimbursement rates were flat between the two years (ANOVA F = 2.26, p = 0.125; Kruskal-Wallis H = 2.26, p = 0.13). Growth concentrated in routine testing, then specialized, pathology, and reference-lab testing.

**COVID-19 impact was minimal by construction.** Restricting to HCPCS `8*` excludes most molecular PCR. Total volume dropped ~20M from 2019 to 2020 (242.9M → 219.8M) and fully rebounded by 2023 (240.6M), while test sparsity rose only ~400K — testing *menus* were not meaningfully reshaped by the pandemic.

**Utilization is extremely sparse and top-heavy.** Tissue exam by pathologist (88305) is the most widely run assay — 2,758 labs at >1,000 runs. ERBR and total volume are massively right-skewed (a few large labs dominate consumption); AVI is near-symmetric and therefore a reliable outlier detector.

**Behavior categorization (14,479 labs, 2018–2023):**

| Category | Labs |
|---|---|
| Stable / Contraction | 12,329 |
| Scaling up on existing menu | 1,835 |
| Higher-cost assay migration (potential upcoding) | 201 |
| Strategic pivot (menu transformation) | 92 |
| Aggressive growth with new menu | 22 |

Whale labs stayed stable; nearly all aggressive growth came from micro labs. Example: NPI 1043244726 went from 7,121 runs of CBC/CMP/TSH (\$9–21 each) in 2018 to 36,451 runs of DNA amplification and IHC assays (\$43–93 each) in 2023.

**Prediction (Total Raw Volume class for 2023, trained on 2018–2022).** Drift slopes alone were weak across all classifiers (F1 ≈ 0.19–0.34). Adding `log1p` 2022 volume plus 2018–2022 mean and SD lifted XGBoost sharply:

| XGBoost feature set | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| Drift slopes only | 0.36 | 0.13 | 0.19 | 69% |
| + log1p 2022 volume | 0.59 | 0.38 | 0.46 | 75% |
| + mean & SD (2018–2022) | **0.62** | 0.37 | 0.46 | 75% |
| + scale_pos_weight 2.4 | 0.50 | **0.55** | **0.52** | 71% |

XGBoost outperformed Random Forest, KNN, Logistic Regression, and Linear SVM. Class rebalancing traded precision for recall without a net gain.

## Target Variables

| Target | Meaning | Model |
|---|---|---|
| **TRV** — Total Raw Volume | Annual testing volume; operational scale | Classification (grow / contract / stable at ±50%) |
| **ERBR** — Estimated Reagent Burn Rate | Σ volume × reagent complexity weight (1–10) | Regression |
| **AVI** — Assay Volatility Index | σ/μ of volume over time; forecast difficulty | Regression |
| **HMRI** — High-Margin Reagent Mix Index | Share of volume from assays >\$200 | Classification (≥90th pct) |
| **RES** — Reimbursement Efficiency Score | Average reimbursement per assay run | Regression |

## Repository

```
data_processing.ipynb        Stage I cleanup, pivoting, PCA, clustering
data_processing_drift.ipynb  Longitudinal drift metrics and categorization
prediction.ipynb             Supervised models (XGBoost, RF, KNN, LR, SVM)
glm_prediction.ipynb         GLM regression experiments
clustering_flow_graph_V4.py  Segmentation flow diagram
ClinicalDiagnostic_ML_Report.tex / .pdf   Full report
newpipeline.tex / .pdf                    Pipeline diagram (TikZ)
ML_project_presentation.pdf               Slide deck
*.png                                     Generated figures
```

## Conclusion

Public CMS data alone is sufficient to reconstruct a usable picture of the US diagnostic lab landscape — segmenting 14,000+ labs, flagging anomalous cost and menu migration, and forecasting volume change. Adding categorical, geographic, and demographic covariates is the clearest path to stronger models and to questions about disease burden, public/private partnership, and resource allocation.
