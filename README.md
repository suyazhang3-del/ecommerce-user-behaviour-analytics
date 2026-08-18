# E-Commerce User Behaviour Analytics

**Business Analytics portfolio case study | Python - MySQL - RF segmentation - K-Means - Apriori**

**Author:** Suya Zhang  
**Project type:** Sanitised public version of an internship analytics case

![Portfolio dashboard](figures/portfolio_dashboard.png)

## Executive summary

This project translates large-scale e-commerce behaviour data into customer, product, and cross-selling decisions. It addresses four questions:

1. Where does behavioural drop-off occur between browsing, consideration, and purchase?
2. Which customer groups should receive different retention or conversion strategies?
3. Which product categories show meaningful co-purchase relationships among high-frequency buyers?
4. Where do traffic and purchase performance diverge at product level?

The original analysis used Python and MySQL. This public repository contains a reproducible, sanitised pipeline and synthetic demonstration data. It does **not** contain company databases, customer records, credentials, or proprietary source material.

## Verified portfolio results

| Area | Verified result | Business interpretation |
|---|---:|---|
| Data scale | 824,405 behaviour events | Supported user- and product-level aggregation |
| Product coverage | 348,606 unique product IDs | Revealed a broad, fragmented assortment |
| RF segmentation | 5,497 purchasers | Monetary value was unavailable, so RF was used instead of RFM |
| K-Means | 4 behaviour clusters | Separated value, engagement, and recency patterns |
| Anomaly screening | 39 high-purchase and 41 high-browsing flags | Identified behaviours requiring review rather than labelling them as fraud |
| VIP basket analysis | 582 high-frequency buyers | Focused co-purchase analysis on the clearest signal group |
| Association rules | 34 rules; maximum lift 6.77 | Generated combinations for controlled cross-selling tests |
| Product gap | 1 overlap between PV Top 20 and Buy Top 20 | Showed that exposure did not reliably translate into purchase activity |

## Analytical workflow

```text
Event validation and cleaning
  -> Event-level behavioural funnel
  -> RF customer segmentation
  -> K-Means behavioural clustering
  -> 99.5th-percentile outlier screening
  -> VIP association-rule mining
  -> Product Top-20 and Pareto analysis
  -> Segment-specific business recommendations
```

## Methods

### 1. Event-level behavioural funnel

The verified aggregate counts were:

- 739,747 browsing events
- 67,989 favourite and cart events
- 16,669 purchase events

The resulting 2.25% PV-to-buy ratio is an **event-count ratio**, not a user- or session-level conversion rate.

![Verified event funnel](figures/verified_event_funnel.png)

### 2. RF segmentation

The data did not contain transaction value, so the model used:

- **Recency:** days since the user's most recent purchase
- **Frequency:** number of purchase events

Purchasers were assigned to four rule-based groups using recency and frequency scores. The public code preserves the RF logic and does not mislabel it as RFM.

![Verified RF segments](figures/verified_rf_segments.png)

### 3. K-Means clustering

Four standardised features were used: recency (`R`), purchase frequency (`F`), browsing activity (`PV`), and consideration activity (`Interest = favourite + cart`). K-Means with four clusters separated high-frequency recent purchasers from high-activity but low-conversion users and other behavioural profiles.

![Verified cluster profiles](figures/verified_cluster_profiles.png)

### 4. Anomaly screening

The 99.5th percentile was used as a review threshold. It identified 39 users with more than 16 purchase events and 41 users with more than 438 browsing events. These are investigation flags rather than confirmed fraud labels.

### 5. Association rules

Association mining was limited to the Top 50 purchased categories. VIP users were purchasers above the 75th percentile of purchase frequency. With minimum support of 2% and lift above 1.1, the original analysis generated 34 rules among 582 VIP users. The strongest rule had lift of 6.77.

![Verified association rules](figures/verified_association_rules.png)

### 6. Product analysis

Product performance was compared across PV, favourite, cart, and purchase counts. Only one product appeared in both the PV Top 20 and Buy Top 20. In addition, 77.11% of products with purchases were required to generate 80% of purchase events, indicating a dispersed rather than highly concentrated purchase pattern.

![Verified product gap](figures/verified_product_gap.png)

## Business recommendations

- **High-value users:** protect retention through relevant benefits, faster checkout, and replenishment prompts.
- **High-consideration users:** test price alerts, comparison content, trust signals, and limited-time incentives.
- **Inactive former buyers:** use category-history messaging and time-bounded win-back tests.
- **VIP cross-selling:** test bundles and recommendation slots for high-lift category pairs.
- **High-PV, low-buy products:** audit product-page content, pricing, reviews, availability, and purchase friction.

## Limitations

- The funnel uses event counts and is not sessionised.
- Transaction value was unavailable; the model is RF, not RFM.
- Category and product IDs were anonymised, limiting category-specific interpretation.
- The analysis is observational and does not establish causal effects.
- Recommendations should be validated through controlled experiments.
- A previous "Top 5 sales-growth categories" claim was excluded because the supporting code measured growth in all behaviour events rather than purchase events only.

## Repository structure

```text
.
|-- README.md
|-- requirements.txt
|-- requirements-db.txt
|-- .env.example
|-- .gitignore
|-- data/
|   |-- README.md
|   `-- demo_user_behavior.csv     # created by the generator
|-- src/
|   |-- generate_demo_data.py
|   |-- pipeline.py
|   `-- export_from_database.py
|-- figures/
|-- docs/
|   `-- case-study.md
`-- UPLOAD_GUIDE_CN.md
```

## Run the public demonstration

```bash
python -m pip install -r requirements.txt
python src/generate_demo_data.py
python src/pipeline.py --input data/demo_user_behavior.csv --output results/demo
```

The demonstration dataset is synthetic and will not reproduce the confidential project's exact results. The verified findings above are portfolio evidence; the demo exists to show that the analytical workflow runs end to end.

## Optional authorised database export

Database export is not required for the demo. For a database that you are authorised to use:

```bash
python -m pip install -r requirements-db.txt
```

Then copy `.env.example` to `.env`, replace the placeholders, and run:

```bash
python src/export_from_database.py --output data/private_export.csv
```

Never commit `.env`, raw exports, or customer-level records.

## Confidentiality statement

This repository is a sanitised educational representation of an internship project. Public code was rewritten for reproducibility. Original company data, credentials, and client materials are excluded.
