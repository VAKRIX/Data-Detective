# Data Detective – The Data Quality Platform

A local-first data quality platform built with **Python, Pandas, and Streamlit**. Data Detective helps users inspect datasets, identify data quality issues, clean data, validate custom rules, and generate structured reports through an interactive interface.

## Features

- **Dataset Upload:** Import CSV and Excel files.
- **Data Overview:** Explore dataset structure, columns, data types, and statistics.
- **Issue Detection:** Identify missing values, duplicate rows, inconsistent text, and invalid email formats.
- **Cleaning Recommendations:** Get suggestions for addressing detected data quality issues.
- **Data Cleaning:** Clean datasets using customizable options.
- **Before & After Comparison:** Compare original and cleaned datasets.
- **Data Validation:** Create custom validation rules and check dataset quality.
- **Data Export:** Export cleaned datasets as CSV files.
- **Excel Reports:** Generate reports with multiple worksheets.

## Application Pages

| Page            | Description                              |
| --------------- | ---------------------------------------- |
| Home            | Upload datasets and access the platform  |
| Data Overview   | Explore dataset structure and statistics |
| Issue Detection | Identify data quality problems           |
| Data Cleaning   | Apply cleaning operations                |
| Validation      | Define and check validation rules        |
| Reports         | Export cleaned data and Excel reports    |

## Tech Stack

- **Python** – Core programming language
- **Pandas** – Data manipulation and analysis
- **Streamlit** – Interactive web application
- **OpenPyXL** – Excel file processing
- **Plotly** – Data visualization
- **Pytest** – Automated testing

## Project Structure

```text
Data-Detective/
├── app.py
├── pages/
├── engines/
├── utils/
├── models/
├── assets/
├── tests/
├── requirements.txt
└── README.md
```

## Privacy

Data Detective is designed as a local-first application. Dataset processing takes place within the application. The platform does not intentionally send uploaded dataset contents to external AI services.

## Screenshots

Application screenshots will be added here.

## Project Goal

To make data quality inspection, cleaning, and validation easier through a simple, interactive, and accessible interface.

---

**Data Detective – Discover issues. Improve data quality.**
