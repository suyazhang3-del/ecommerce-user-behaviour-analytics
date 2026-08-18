# Case Study: E-Commerce User Behaviour Analytics

## Decision context

The business needed a clearer view of how users moved from browsing to purchase, which customers warranted differentiated treatment, and which product combinations could support cross-selling. The assortment was large and purchase activity was dispersed, making simple "top product" reporting insufficient.

## My analytical contribution

- Structured and aggregated large-scale behaviour logs with Python and MySQL.
- Built a transparent RF customer segmentation because transaction value was unavailable.
- Applied K-Means to combined value and engagement features.
- Screened extreme behaviours using percentile thresholds.
- Used association-rule mining to identify VIP category relationships.
- Connected customer and product findings to targeted operating recommendations.

## Verified scale and outcomes

- 824,405 logged behaviour events across 348,606 unique product IDs.
- 5,497 purchasers included in the RF segmentation.
- Four K-Means behaviour clusters.
- 39 high-purchase and 41 high-browsing review flags.
- 582 VIP users included in the focused basket analysis.
- 34 association rules, with maximum lift of 6.77.
- One overlap between the PV Top 20 and Buy Top 20.
- 77.11% of selling products were needed to generate 80% of purchase events.

## Why the analysis matters

The results showed that behaviour differed materially across users. High purchase frequency did not always correspond to high browsing activity, and some users demonstrated strong interest without purchases. At product level, exposure and purchase rankings were largely disconnected. Together, these findings supported differentiated strategies instead of a single campaign for all users and products.

## Recommended actions

1. Protect high-value purchasers with relevant benefits and reduced checkout friction.
2. Use price alerts, comparison content, and trust signals for high-consideration users.
3. Re-engage inactive former buyers through category-history messaging and time-bounded tests.
4. Test bundles for high-lift category combinations among VIP customers.
5. Diagnose high-PV, low-buy products through product-page, pricing, review, and availability experiments.

## Analytical integrity

This case study distinguishes observed associations from causal effects. It labels the funnel as event-level, uses RF rather than RFM, treats extreme behaviour as review flags, and excludes an unsupported "sales growth" claim where the underlying code measured total behaviour activity.
