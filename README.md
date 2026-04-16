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

The system simulates a retail environment where historical sales data and real-time customer behavior events are ingested, processed, and analyzed.

---

## Architecture

The pipeline consists of:

- **Batch ingestion** from CSV files
- **Streaming ingestion** using Kafka
- **NoSQL storage** for raw events (MongoDB Atlas)
- **SQL storage** for structured and analytical data (PostgreSQL)
- **Data warehouse layer** for OLAP queries

---

## Key Concepts Implemented

- OLTP vs OLAP
- Data Lake (raw data storage)
- Data Warehouse (analytical layer)
- ETL and ELT processes
- Normalization and denormalization
- Batch and streaming pipelines

---

## Tech Stack

- Python
- Apache Kafka
- PostgreSQL
- MongoDB Atlas
- Docker Compose

---

## Project Structure
- data/ -> Raw data (data lake)
- scripts/ -> Batch and streaming pipelines
- sql/ -> DDL, transformations, and analytics
- docs/ -> Architecture and documentation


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

🚧 In progress – building core pipeline components

---

## Future Improvements

- Workflow automation with n8n
- AI-generated insights using OpenAI API
- Cloud deployment (AWS/Azure)

---
