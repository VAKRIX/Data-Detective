

# 🔎 Data Detective

### Your Personal Data Quality Platform

Data Detective is a Python-based data quality platform built with Streamlit. It helps users inspect datasets, identify data quality issues, clean data, validate datasets, and generate useful reports.

## 🚀 Features

- **Data Overview & Profiling:** Explore dataset structure, data types, missing values, and statistical summaries.
- **Issue Detection:** Detect missing values, duplicate records, inconsistent text, invalid emails, negative values, outliers, and suspicious data types.
- **Data Cleaning:** Remove duplicates, handle missing values, standardize text, convert data types, fix dates, and handle outliers.
- **Data Validation:** Validate datasets using customizable rules.
- **Smart Recommendations:** Get suggestions based on detected data quality issues.
- **Reports & Exports:** Review data quality results and export reports.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| Plotly | Interactive visualizations |
| Pandera | Data validation |
| OpenPyXL | Excel file handling and export |
| Requests | HTTP requests for feedback and bug reporting |
| Pytest | Automated testing |

## 📂 Project Structure

```text
Data-Detective/
│
├── app.py
├── requirements.txt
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

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd Data-Detective
```

Replace `<YOUR_REPOSITORY_URL>` with your actual GitHub repository URL.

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

The application will be available through the local URL displayed in your terminal.

## 📊 Data Validation Rules

Data Detective supports several validation rules:

- **Required:** Checks whether values are present.
- **Unique:** Checks whether values are unique.
- **Numeric Range:** Checks whether numeric values fall within a specified range.
- **Allowed Values:** Checks whether values belong to an accepted list.
- **Email Format:** Checks email formatting.

## 📁 Supported File Formats

- CSV
- Excel (`.xlsx`)

CSV files are loaded with UTF-8 BOM support and a `cp1256` fallback for compatible Arabic-encoded files.

Excel workbooks can be loaded with their available sheets.

## 🧪 Running Tests

The project includes automated tests using Pytest.

Run the test suite from the project root:

```bash
pytest
```

## 🔐 Privacy & Security

- Keep API keys, credentials, and private configuration files out of source control.
- Do not upload private datasets or sensitive information.
- Add `.env` and `.streamlit/secrets.toml` to `.gitignore` when applicable.

## 👨‍💻 Project Goal

Data Detective aims to make data quality inspection and preparation easier through an interactive platform that combines profiling, issue detection, cleaning, validation, and reporting.

---

**Data-Driven Decisions Start with Data Quality.**

