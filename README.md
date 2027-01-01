# 🔎 Data Detective

### Your Personal Data Quality Platform

[![Tests](https://github.com/VAKRIX/Data-Detective/actions/workflows/tests.yml/badge.svg)](https://github.com/VAKRIX/Data-Detective/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)
[![Pytest](https://img.shields.io/badge/Pytest-Testing-0A9EDC?logo=pytest&logoColor=white)](https://pytest.org/)
[![License](https://img.shields.io/badge/License-Proprietary-red)](LICENSE)

**Data Detective** is a Python-based data quality platform built with Streamlit. It helps users understand, inspect, clean, and validate datasets before using them for analysis.

Instead of manually searching for data problems, Data Detective brings essential data quality operations together in one interactive application.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Screenshots](#-screenshots)
- [Features](#-features)
- [Application Modules](#-application-modules)
- [Technology Stack](#️-technology-stack)
- [Project Structure](#-project-structure)
- [Supported File Formats](#-supported-file-formats)
- [Data Validation Rules](#-data-validation-rules)
- [Installation](#️-installation)
- [Running Tests](#-running-tests)
- [Privacy & Security](#-privacy--security)
- [License](#-license)
- [Project Goal](#-project-goal)
- [Author](#-author)

---

## 🎯 Overview

Data quality is an essential step in every data analysis workflow.

Data Detective provides an interactive environment to:

- Explore dataset structure and statistical summaries.
- Identify common data quality issues.
- Apply cleaning operations.
- Validate data using customizable rules.
- Generate reports to review data quality results.

**Data-Driven Decisions Start with Data Quality.**

---

## 🖼️ Screenshots

### Home

![Data Detective Home](screenshots/home.png)

### Data Overview

![Data Overview](screenshots/overview.png)

### Data Cleaning

![Data Cleaning](screenshots/cleaning.png)

---

## 🚀 Features

| Feature                   | Description                                                                                                      |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| **Data Profiling**        | Explore columns, data types, missing values, and statistical summaries.                                          |
| **Issue Detection**       | Identify duplicates, missing values, inconsistent text, invalid emails, negative values, and potential outliers. |
| **Data Cleaning**         | Handle missing values, remove duplicates, standardize text, convert data types, fix dates, and manage outliers.  |
| **Data Validation**       | Apply customizable validation rules to check data consistency.                                                   |
| **Smart Recommendations** | Receive suggestions based on detected data quality issues.                                                       |
| **Reports & Exports**     | Review data quality results and export reports to Excel.                                                         |

---

## 🧩 Application Modules

The application is organized into five main modules:

1. **Data Overview** – Explore the dataset and understand its structure.
2. **Issue Detection** – Identify potential data quality problems.
3. **Data Cleaning** – Apply cleaning operations to improve dataset quality.
4. **Validation** – Check datasets against defined validation rules.
5. **Reports** – Review results and export reports.

---

## 🛠️ Technology Stack

| Technology     | Purpose                                      |
| -------------- | -------------------------------------------- |
| Python         | Core application logic                       |
| Streamlit      | Interactive web application                  |
| Pandas         | Data processing and analysis                 |
| Plotly Express | Interactive visualizations                   |
| Pandera        | Data validation                              |
| OpenPyXL       | Excel file handling and export               |
| Requests       | HTTP requests for feedback and bug reporting |
| Pytest         | Automated testing                            |

---

## 📂 Project Structure

```text
Data-Detective/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── app.py
├── requirements.txt
├── LICENSE
├── README.md
│
├── screenshots/
│   ├── home.png
│   ├── overview.png
│   └── cleaning.png
│
├── assets/
│   ├── data_detective_icon.svg
│   ├── data_detective_logo.svg
│   └── homelogo.svg
│
├── engines/
│   ├── cleaner.py
│   ├── issue_detector.py
│   ├── profiler.py
│   ├── recommender.py
│   └── validator.py
│
├── pages/
│   ├── 1_Data_Overview.py
│   ├── 2_Issue_Detection.py
│   ├── 3_Data_Cleaning.py
│   ├── 4_Validation.py
│   └── 5_Reports.py
│
├── tests/
│   ├── test_cleaner.py
│   ├── test_issue_detector.py
│   ├── test_profiler.py
│   ├── test_recommender.py
│   └── test_validator.py
│
└── utils/
    └── style.py
```

---

## 📁 Supported File Formats

Data Detective supports:

- **CSV** (`.csv`)
- **Excel** (`.xlsx`)

### CSV Compatibility

- UTF-8 BOM encoding support.
- `cp1256` fallback for compatible Arabic-encoded CSV files.

### Excel Compatibility

- Excel workbooks can be loaded with their available sheets.

---

## ✅ Data Validation Rules

Data Detective supports the following validation rules:

| Rule               | Description                                                  |
| ------------------ | ------------------------------------------------------------ |
| **Required**       | Checks whether values are present.                           |
| **Unique**         | Checks whether values are unique.                            |
| **Numeric Range**  | Checks whether numeric values fall within a specified range. |
| **Allowed Values** | Checks whether values belong to an accepted list.            |
| **Email Format**   | Checks email formatting.                                     |
| **Data Types**     | Checks whether values match expected data types.             |

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/VAKRIX/Data-Detective.git
cd Data-Detective
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows CMD:**

```cmd
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser using the local URL displayed in the terminal.

---

## 🧪 Running Tests

The project includes automated tests written with Pytest.

Run the test suite from the project root:

```bash
python -m pytest -v
```

### Continuous Integration

GitHub Actions automatically runs the test suite when code is pushed to the `main` branch or when a pull request targets `main`.

The workflow configuration is located at:

```text
.github/workflows/tests.yml
```

You can check the latest test results through the [GitHub Actions page](https://github.com/VAKRIX/Data-Detective/actions).

---

## 🔐 Privacy & Security

- Keep API keys, credentials, and private configuration files out of source control.
- Avoid uploading private or sensitive datasets.
- Store secrets using Streamlit secrets or environment variables.
- Keep `.env` and `.streamlit/secrets.toml` excluded from Git.

---

## 📜 License

This project is proprietary software. All rights are reserved by the copyright holder.

Viewing this repository does not grant permission to use, copy, modify, distribute, or reproduce the software.

See the [LICENSE](LICENSE) file for the full terms.

---

## 🎯 Project Goal

Data Detective aims to simplify data quality inspection and preparation by combining profiling, issue detection, cleaning, validation, and reporting in one interactive platform.

The project emphasizes modular code organization and practical data preparation workflows.

---

## 👨‍💻 Author

**Mohamed Ahmed Medany**

Computer Science & AI Student | Aspiring Data Analyst

[GitHub – VAKRIX](https://github.com/VAKRIX)

---

**Data-Driven Decisions Start with Data Quality.**
