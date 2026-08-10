# E-Commerce Sales & Customer Intelligence Dashboard

An end-to-end data analytics project simulating a large-scale Indian e-commerce marketplace — covering data generation, warehousing, RFM customer segmentation, and business intelligence dashboarding. Built as a portfolio project to demonstrate the full analytics engineering lifecycle: from raw data generation to actionable business insight.

---

## Business Problem

E-commerce marketplaces sit on enormous transactional data but often struggle to convert it into decisions. This project simulates a realistic Indian e-commerce platform and answers four core business questions a real analytics/BI team would be asked to solve:

1. **Where is revenue coming from, and is it growing?**
   Track revenue, order volume, and average order value across time, product categories, and seasons — including the impact of major Indian sale events (Big Billion Days, Diwali, Republic Day sales, etc.).

2. **Which customers matter most, and who is at risk of churning?**
   Segment the customer base using RFM (Recency, Frequency, Monetary) analysis to identify Champions, Loyal Customers, At-Risk, and Lost segments — enabling targeted retention strategy instead of one-size-fits-all marketing.

3. **Is delivery performance hurting customer satisfaction?**
   Quantify the relationship between delivery delays and review scores/ratings, broken down by geography — surfacing which regions (tier-2/3 cities in particular) are dragging down customer experience.

4. **How healthy is the marketplace's operational funnel?**
   Monitor cancellation rates, return rates, and seller performance to catch operational issues before they erode margin or reputation.

These are the same categories of questions asked of Data Analysts / BI Engineers / Data Engineers at real e-commerce, retail, and marketplace companies — this project was deliberately built in the e-commerce domain (rather than BFSI) to diversify a portfolio otherwise centered on banking/fintech data.

---

## Key Insight Highlights

Three insights this dataset was deliberately engineered to surface (and which were validated via SQL before any dashboard was built):

| Insight | Evidence |
|---|---|
| **Delivery delays are geography-driven** | Avg delivery delay ranges from **1.40 days (Delhi)** to **4.45 days (Guwahati)** — a clear tier-1 vs tier-2/3 gap |
| **Delivery delay directly erodes review scores** | Avg review score drops from **4.09 (0-day delay)** to **3.09 (6+ day delay)** — a ~24% satisfaction drop |
| **Revenue concentration follows the Pareto principle** | ~24% of customers (Champions segment) drive a disproportionate share of total revenue, while a similarly sized segment (Lost) has gone dormant |

---

## Tech Stack

| Layer | Tools |
|---|---|
| Data Generation | Python (NumPy, Pandas, Faker) |
| Database / Warehouse | MySQL 8.0 |
| Data Modeling | Star schema (Kimball-style dimensional model) |
| BI / Visualization | Power BI Desktop (Import mode, DAX) |
| Analytics | RFM segmentation (Python, scikit-learn-free statistical approach) |
| AI-Assisted Layer | LLM-generated narrative commentary on dashboard trends |
| Version Control | Git / GitHub |

---

## Project Architecture

```
┌─────────────────────┐     ┌──────────────────────┐     ┌───────────────────────┐
│   Data Generation    │     │      MySQL 8.0        │     │      Power BI          │
│   (Python/NumPy)      │────▶│   Star Schema DW       │────▶│   Import Mode Model    │
│                        │     │                        │     │                        │
│  - dim_date            │     │  9 tables, ~13M+ rows │     │  DAX measures          │
│  - dim_customers       │     │  LOAD DATA INFILE      │     │  RFM visuals           │
│  - dim_products        │     │  bulk load              │     │  Geo delay heatmap    │
│  - dim_sellers         │     │                        │     │  Sentiment analysis   │
│  - dim_geography       │     │                        │     │                        │
│  - fact_orders         │     │                        │     │                        │
│  - fact_order_items    │     │                        │     │                        │
│  - fact_payments       │     │                        │     │                        │
│  - fact_reviews        │     │                        │     │                        │
└─────────────────────┘     └──────────────────────┘     └───────────────────────┘
         │                                                              │
         │                                                              ▼
         ▼                                                    ┌───────────────────────┐
┌─────────────────────┐                                      │  AI Commentary Layer   │
│  RFM Segmentation     │                                      │  (LLM-generated         │
│  (Python, quintile     │                                      │  narrative insights    │
│  scoring)               │                                      │  on trend shifts)       │
└─────────────────────┘                                      └───────────────────────┘
```

### Data Model (Star Schema)

**Dimension tables**
- `dim_date` — calendar table with festive-season flags (2022–2025 buffer)
- `dim_customers` — 300,000 customers with RFM-derived segments
- `dim_products` — 8,000 SKUs across 8 categories
- `dim_sellers` — 500 marketplace sellers with tier classification
- `dim_geography` — 20 Indian cities with region and delivery-baseline metadata

**Fact tables**
- `fact_orders` — 3,000,000 orders
- `fact_order_items` — ~5,000,000 line items
- `fact_payments` — 3,000,000 payment records
- `fact_reviews` — ~1,620,000 customer reviews

**Total dataset size: ~13M+ rows**, generated with intentional realism — Pareto-distributed customer purchase behavior, festive-season order spikes, geography-linked delivery delays, and delay-correlated review sentiment — rather than uniform random data.

---

## Repository Structure

```
ecommerce-dashboard-project/
├── data/
│   ├── raw/              # Generated CSVs (gitignored — regenerate via scripts)
│   └── processed/        # Cleaned/transformed CSVs (gitignored)
├── scripts/
│   ├── generation/       # Python data generation scripts (01–07)
│   └── analysis/         # RFM segmentation and analytical scripts
├── sql/
│   ├── schema/           # CREATE TABLE DDL, seed data
│   └── queries/          # Validation and insight queries
├── config/               # DB connection config
├── notebooks/            # Exploratory analysis
├── docs/                 # Architecture notes, screenshots
├── .env.example           # Template for DB credentials (never commit real .env)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup & Reproduction

### Prerequisites
- Python 3.10+
- MySQL Server 8.0+
- Power BI Desktop (Windows)

### 1. Clone and set up environment
```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-dashboard-analytics.git
cd ecommerce-dashboard-analytics
python -m venv venv
source venv/Scripts/activate   # Git Bash on Windows
pip install -r requirements.txt
```

### 2. Configure database credentials
```bash
cp .env.example .env
# Edit .env with your MySQL credentials
```

### 3. Create the database and schema
```bash
mysql -u root -p -e "CREATE DATABASE ecommerce_dashboard CHARACTER SET utf8mb4;"
mysql -u root -p ecommerce_dashboard < sql/schema/01_create_tables.sql
mysql -u root -p ecommerce_dashboard < sql/schema/02_seed_geography.sql
```

### 4. Generate the dataset
```bash
python scripts/generation/01_generate_dim_date.py
python scripts/generation/02_generate_dim_customers.py
python scripts/generation/03_generate_dim_sellers.py
python scripts/generation/04_generate_dim_products.py
python scripts/generation/05_generate_fact_orders_and_items.py
python scripts/generation/06_generate_fact_payments.py
python scripts/generation/07_generate_fact_reviews.py
```

### 5. Load into MySQL
See `sql/queries/load_all.sql` for the full `LOAD DATA LOCAL INFILE` sequence (requires `local_infile=1` enabled on both client and server).

### 6. Run RFM segmentation
```bash
python scripts/analysis/01_rfm_segmentation.py
```

### 7. Connect Power BI
Open Power BI Desktop → Get Data → MySQL Database → connect to `ecommerce_dashboard` in **Import mode** → load all dimension and fact tables (skip `staging_customer_rfm`).

---

## Dashboard Pages

| Page | Focus |
|---|---|
| Executive Overview | Revenue, orders, cancellation/return rates, category performance |
| Customer Intelligence | RFM segmentation, customer lifetime value, churn risk |
| Delivery & Geography | Delivery delay heatmap by region, on-time performance |
| Reviews & Sentiment | Review score trends, delay-sentiment correlation, category sentiment |
| Seller Performance | Revenue by seller tier, top sellers, seller city analysis |

---

## Author

**Sayan Sarkar**
Data Engineer | DP-700 Certified (Microsoft Fabric Data Engineer Associate)
Built as part of a diversified analytics portfolio spanning e-commerce domain analysis, alongside separate predictive analytics and end-to-end pipeline projects.

---

## License

This project uses synthetically generated data for portfolio/educational purposes. No real customer, order, or business data is included.