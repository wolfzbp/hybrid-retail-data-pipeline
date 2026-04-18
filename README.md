# Hybrid Retail Data Pipeline

## 🚀 End-to-End Data Engineering Project

This project demonstrates a production-style hybrid data pipeline combining:

- Batch processing (historical data ingestion)
- Real-time event streaming (Kafka)
- SQL and NoSQL data storage
- OLTP and OLAP architectures
- 
## Overview
This project implements a hybrid data engineering pipeline that integrates batch and near real-time data processing using SQL and NoSQL systems.

The system simulates a retail environment where historical sales data and real-time customer behavior events are ingested, processed, stored, and transformed into analytical outputs.

---

## Project Goals

This project was designed to demonstrate:

- Batch data ingestion from multiple structured sources
- Near real-time event streaming with Kafka
- SQL and NoSQL data storage responsibilities
- OLTP and OLAP architectures
- ETL and ELT processing
- Data warehouse and analytical marts design
- Reproducible local execution with Docker
- Hybrid local-cloud architecture using MongoDB Atlas

---

## Architecture

### Batch Flow
- CSV files generated with Faker are loaded into a raw landing zone and then processed through staging, OLTP, DWH, and marts layers.

```text
Faker -> CSV files -> staging -> OLTP -> DWH -> marts
```
### Streaming Flow

Synthetic customer events are produced into Kafka, consumed in near real-time, stored in MongoDB Atlas as raw JSON documents, flattened into PostgreSQL staging, and transformed into analytical event marts.

```text
Producer -> Kafka -> Consumer -> MongoDB Atlas
                           -> PostgreSQL staging -> DWH -> marts
```

- **Streaming ingestion** using Kafka
- **NoSQL storage** for raw events (MongoDB Atlas)
- **SQL storage** for structured and analytical data (PostgreSQL)
- **Data warehouse layer** for OLAP queries

---

## Key Concepts Implemented

### OLTP

The oltp schema stores normalized operational data:

- customers
- products
- sales

### OLAP

The dwh and marts schemas support analytics:

- dimensions
- fact tables
- KPI marts

### Data Lake

Raw files are stored in:

```text
data/data_lake/raw/
```

### Data Warehouse

The PostgreSQL warehouse layer includes:

- dwh.dim_customers
- dwh.dim_products
- dwh.fact_sales
- dwh.fact_events

### Data Marts

Analytical outputs are stored in:

- marts.kpi_sales_by_hour
- marts.kpi_top_products
- marts.kpi_event_funnel

### ETL and ELT

- ETL is used for raw file generation and loading
- ELT is used for SQL-based transformations inside PostgreSQL

### Normalization and Denormalization

- normalized design in oltp
- denormalized analytical views/tables in marts

---

## Tech Stack

- Python
- Pandas
- Faker
- Apache Kafka
- PostgreSQL
- MongoDB Atlas
- SQLAlchemy
- Docker Compose

---

## Project Structure

``` text
hybrid-retail-data-pipeline/
├── README.md
├── .gitignore
├── requirements.txt
├── docker-compose.yml
├── .env.example
├── data/
│   └── data_lake/
│       └── raw/
│           ├── batch/
│           └── streaming/
├── docs/
│   ├── architecture/
│   ├── screenshots/
│   └── presentation/
├── sql/
│   ├── ddl/
│   ├── transformations/
│   └── quality/
├── scripts/
│   ├── batch/
│   ├── streaming/
│   ├── warehouse/
│   ├── quality/
│   └── utils/
├── tests/
└── notebooks/
```
--- 
## PostgreSQL Schema Design
### oltp

Operational relational model:

- oltp.customers
- oltp.products
- oltp.sales

### staging

Intermediate landing layer:

- staging.raw_customers
- staging.raw_products
- staging.raw_sales
- staging.stream_events_flat

### dwh

Warehouse layer:

- dwh.dim_customers
- dwh.dim_products
- dwh.fact_sales
- dwh.fact_events

### marts

Analytical outputs:

- marts.kpi_sales_by_hour
- marts.kpi_top_products
- marts.kpi_event_funnel

---
## MongoDB Design

MongoDB Atlas stores raw event documents in:

- database: hybrid_retail_data_pipeline
- collection: customer_events

This allows flexible storage of JSON event payloads before relational transformation.

---


## Pipeline Flow

### Batch
CSV → Python → PostgreSQL (OLTP → DWH → marts)

### Streaming
Producer → Kafka → Consumer → MongoDB → PostgreSQL (analytics)

---
## Data Generation

Synthetic datasets are generated using Faker to simulate realistic customer, product, and transaction data.

## Streaming Layer

Real-time events are processed through Kafka:

- Producer simulates user behavior
- Consumer stores raw events in MongoDB Atlas
- Events are transformed into PostgreSQL for analytics
- Funnel KPIs are built in the data mart

## Status

Implemented:

- Dockerized infrastructure
- Batch pipeline
- Streaming producer
- Streaming consumer
- MongoDB raw event storage
- PostgreSQL staging / OLTP / DWH / marts
- Event funnel analytics
- Resettable demo workflow

---

## Future Improvements

Possible next steps:

- n8n workflow automation
- OpenAI API integration for automated KPI summaries
- Deployment of selected components to AWS or Azure
- Dashboard layer with Streamlit or BI tooling
- Better Kafka offset and consumer orchestration
- Automated testing and CI/CD

---
