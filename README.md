# olist-ecommerce-data-pipeline
# Olist E-Commerce Data Warehouse

An end-to-end Data Engineering project using Python and Pandas to build an ETL pipeline for the Brazilian Olist E-Commerce dataset.

## Project Overview

The goal of this project is to transform raw e-commerce data into clean, structured, and reliable datasets using the Medallion Architecture.

The project follows three layers:

- **Bronze:** Raw data ingestion
- **Silver:** Data cleaning, transformation, and validation
- **Gold:** Business-ready datasets for analytics (Planned)

## Tech Stack

- Python
- Pandas
- Apache Parquet
- Git & GitHub
- VS Code

## Project Structure

```text
ETL_pipeline/
│
├── Bronze/              # Raw data stored as Parquet
├── Silver/              # Cleaned and transformed data
│
├── Extract/
│   ├── extract.py
│   └── raw/
│
├── Transform/
│   ├── transformer.py
│   ├── common.py
│   ├── customers.py
│   ├── orders.py
│   ├── order_item.py
│   ├── order_payments.py
│   ├── products.py
│   ├── sellers.py
│   ├── reviews.py
│   ├── geolocation.py
│   └── category_translation.py
│
└── main.py
```

## ETL Pipeline

### 1. Bronze Layer

- Extract raw CSV datasets
- Convert CSV files into Parquet
- Preserve original data
- Perform initial data profiling

### 2. Silver Layer

- Data type conversion
- Missing value handling
- Duplicate detection
- String standardization
- Primary key validation
- Business rule validation

### 3. Gold Layer (Upcoming)

- Dimensional data modeling
- Fact and dimension tables
- Business analytics

## How to Run

Install dependencies:

```bash
pip install pandas pyarrow
```

Configure the local data paths in `main.py`.

Run Bronze Layer:

```bash
python main.py --layer bronze
```

Run Silver Layer:

```bash
python main.py --layer silver
```

Run both layers:

```bash
python main.py --layer all
```

## Current Progress

- [x] Bronze Layer ingestion
- [x] Data profiling
- [x] Transformation functions for 9 datasets
- [x] Initial Silver transformations for Products, Sellers, and Category Translation
- [ ] Integrate and test remaining Silver transformations
- [ ] Cross-table data quality validation
- [ ] Gold Layer development
- [ ] Analytics and reporting

## Dataset

Brazilian E-Commerce Public Dataset by Olist.

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

## Future Improvements

- Automated data quality checks
- Structured logging
- Gold Layer dimensional modeling
- SQL analytics
- Pipeline automation

## Author

**Navjot Kaur**

Data Engineering Learning Project