# Task 1 - Foundational Setup and Exploratory Data Analysis

**Student:** Soham Gaikwad  
**Internship:** Data Analytics, ApexPlanet Software Pvt. Ltd.  
**Dataset:** Tableau Sample Superstore Orders (2026-07-23)

## Dataset overview

- 10,194 cleaned order-line records and 28 fields.
- Coverage: 2023-01-03 through 2026-12-30.
- 5,111 orders, 804 customers and 1,862 products.

## Cleaning summary

- Missing cells after cleaning: 0.
- Duplicate rows removed: 0.
- Invalid rows removed: 0.
- Sales outliers flagged: 1,183.
- Profit outliers flagged: 1,913.
- Original sales/profit values were retained for business totals. Separate capped copies support robust visual and modelling checks.

## Calculated findings

1. **Technology led sales at $839,893.28.** This identifies the largest revenue pool; inventory and campaign planning should protect its availability.
2. **Technology led profit at $146,543.38.** Revenue leadership and profit leadership should be reviewed together before allocating budget.
3. **West produced the highest sales at $739,813.61.** Regional practices from this market are candidates for replication.
4. **Tables generated $-17,753.21 in profit.** Its negative result merits pricing, discount and product-level review.
5. **2026-11 was the strongest sales month at $118,454.51.** This peak should inform staffing and inventory planning.
6. **Discount and profit correlation was -0.219.** The direction and magnitude support tighter discount governance rather than indiscriminate promotions.

## Recommendations

1. Review discounts of 40% or more by sub-category and customer before approval.
2. Protect availability of the highest-sales category while steering mix toward the most profitable category.
3. Create a monthly exception report for products and sub-categories with negative cumulative profit.

## Limitations

The dataset represents a fictitious Superstore, contains transaction lines rather than product cost detail, and cannot establish causality between discount and profit. IQR flags identify statistical extremes, not errors.
