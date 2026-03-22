# 🚀 E-Commerce Data Pipeline & Dashboard

## 📌 Project Overview

This project demonstrates an end-to-end data engineering pipeline that automates data generation, ingestion, transformation, and visualization.

## 📸 Screenshots

## 📊 Power BI Dashboard
![Dashboard](images/dashboard.png)

## ☁️ BigQuery Tables
![BigQuery](images/bigquery.png)

## 🏗️ Architecture Diagram
![Architecture](images/architecture.png)

## 🧱 Architecture

Python → BigQuery → SQL (ELT) → Power BI Dashboard

## ⚙️ Features

* Automated data generation using Python
* Cloud data storage using BigQuery
* ELT transformation (fact & dimension tables)
* Power BI dashboard with KPIs
* Task Scheduler automation using .bat file

## 🛠️ Technologies Used

* Python (Pandas)
* Google BigQuery
* SQL
* Power BI
* Windows Task Scheduler

## 🔄 Pipeline Flow

Scheduler → .bat → Python → BigQuery (raw) → SQL → Power BI

## 📊 Dashboard Insights

* Total Revenue
* Revenue Trend
* Top Products
* City-based filtering

## ⚠️ Note

Credentials and sensitive files are excluded using .gitignore.
