# DSS Scholarship Eligibility System

**A Fuzzy Logic-Based Decision Support System for Scholarship Eligibility Assessment** using three methods: **Mamdani, Zero-Order Sugeno, and Tsukamoto**.

This application is built with Python and Streamlit. It helps users review student data, choose assessment criteria, set fuzzy categories, check decision rules, and compare results from different fuzzy methods.

> **Project status:** Academic prototype. The scores and results are produced by a mathematical model. They are not official scholarship decisions. The criteria, membership functions, rules, Sugeno constants, and decision limits must be reviewed and approved by people who understand the scholarship policy.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Fuzzy Methods](#fuzzy-methods)
- [How to Use the Application](#how-to-use-the-application)
- [Dataset](#dataset)
- [Technology and Dependencies](#technology-and-dependencies)
- [Installation and Setup](#installation-and-setup)
- [Repository Structure](#repository-structure)
- [Model Configuration](#model-configuration)
- [Limitations and Method Notes](#limitations-and-method-notes)
- [Data Privacy and Security](#data-privacy-and-security)
- [References](#references)
- [License](#license)

## Project Overview

The **DSS Scholarship Eligibility System** (referred to as **SCPK** in the application) is a Decision Support System that uses fuzzy logic to calculate a score and suggest an eligibility category based on selected criteria.

The application provides three fuzzy methods in one interface. Users can select numeric columns from the active dataset, set the direction of each criterion, choose the number of fuzzy categories, review membership functions and decision rules, and evaluate one student or all available records.

SCPK is intended for learning, testing, and academic decision-support projects. It does not replace document checks, administrative review, or the official decision made by a scholarship provider.

## Features

### 1. Choose a Fuzzy Method

Users can choose one of three methods:

- **Mamdani** — combines fuzzy outputs from the rules and converts them into a final score using the centroid method.
- **Zero-Order Sugeno** — uses a fixed number (constant) as the result of each rule.
- **Tsukamoto** — uses monotonic output membership functions to calculate a clear result for each rule.

### 2. Choose Assessment Criteria from the Dataset

The application reads the columns in the active dataset and identifies possible numeric columns. Users can choose more than three criteria from the **Admin Settings** tab.

Columns that look like IDs, target labels, or sensitive demographic information are not suggested automatically as assessment criteria. However, users should still check the detected columns because column names and data formats may be different between datasets.

### 3. Set Categories and Membership Functions

For each selected criterion, users can set:

- the assessment direction: **Positive** or **Negative**;
- the number of fuzzy categories: from 2 to 5;
- the membership function settings based on the data range.

The application supports triangular membership functions (`trimf`) and trapezoidal membership functions (`trapmf`).

### 4. Create and Review Decision Rules

The application provides two ways to create decision rules:

- **Reference scholarship model:** when the settings match the required three-variable model, the application uses the 27 rules from `testing.ipynb`.
- **Other variable settings:** the application creates an initial rule suggestion using an *equal-weight* approach. It uses the category order and the direction of each criterion.

The rules are shown so users can review them before using the results. The *equal-weight* approach is only an initial suggestion. It does not learn rules from the dataset.

### 5. Evaluation and Visualization

The application provides:

- an eligibility evaluation for one student;
- score calculation for all rows in the active dataset;
- membership degree details for each active criterion;
- membership function and fuzzy output charts;
- dataset summary statistics;
- student ranking based on eligibility scores;
- search and filter tools in the **Original Data** tab.

### 6. Local Data Management

The application can add an evaluated student to the active dataset, show the data, delete a row by ID after confirmation, and download a copy of the dataset as a CSV file.

> The current version reads the dataset from a local file defined in the code. The repository version **does not provide a CSV upload button in the browser**.

---

## Fuzzy Methods

All three methods calculate input membership degrees and use the MIN operator for the AND condition. The main difference is how each method creates rule outputs and calculates the final score.

### Fuzzy Mamdani

The application follows these steps:

1. Calculate the membership degree of each input.
2. Calculate each rule's strength using the MIN operator for AND.
3. Apply each rule using MIN (output clipping).
4. Combine the rule outputs using MAX.
5. Convert the combined fuzzy output into a clear score using numerical centroid defuzzification.

For the reference scholarship profile, the output membership functions use these settings:

| Decision | Function | Parameters |
|---|---|---|
| Rejected | Trapezoidal (`trapmf`) | `[0, 0, 30, 50]` |
| Considered | Triangular (`trimf`) | `[40, 60, 80]` |
| Accepted | Trapezoidal (`trapmf`) | `[70, 85, 100, 100]` |

The numerical centroid is calculated over the output range from 0 to 100, using a grid step of 0.25.

### Zero-Order Fuzzy Sugeno

In zero-order Sugeno, each rule has a constant as its output. The final score is calculated using a weighted average:

\[
z^* = \frac{\sum_{i=1}^{n} \alpha_i z_i}{\sum_{i=1}^{n} \alpha_i}
\]

Where:

- \(\alpha_i\) is the firing strength of rule \(i\);
- \(z_i\) is the constant output of rule \(i\);
- \(z^*\) is the final score.

The initial constants in the reference scholarship profile are:

| Decision | Constant |
|---|---:|
| Rejected | 20.16 |
| Considered | 60.00 |
| Accepted | 88.59 |

These constants are model settings. They are not universal values required by Sugeno theory. Their selection and effect on the results should be explained and checked before real use.

### Fuzzy Tsukamoto

In Tsukamoto, each rule produces a clear value \(z_i\) by using the inverse of a monotonic output membership function. With a lower decision limit \(L\) and an upper decision limit \(U\), the inverse functions are:

- low output (monotonically decreasing): \(z = L(1-\alpha)\);
- middle output (monotonically increasing): \(z = L + (U-L)\alpha\);
- high output (monotonically increasing): \(z = U + (100-U)\alpha\).

The final score is calculated using a weighted average:

\[
z^* = \frac{\sum_{i=1}^{n} \alpha_i z_i}{\sum_{i=1}^{n} \alpha_i}
\]

### Decision Categories

The default limits in the scholarship profile are 45 and 70:

| Score range | Decision |
|---|---|
| Score < 45 | Rejected |
| 45 ≤ Score ≤ 70 | Considered |
| Score > 70 | Accepted |

A score of exactly 45 or 70 is placed in the **Considered** category.

### Activity Bonus

The application also provides activity bonuses. These points are calculated **separately from the fuzzy inference**:

| Activity | Bonus |
|---|---:|
| Extracurricular activity | +2 |
| Sports | +2 |
| Music | +1 |
| Volunteering / social activity | +2 |

A bonus is not added again for an activity that is already selected as a fuzzy criterion. This helps avoid counting the same activity twice. The final score after the bonus is limited to a maximum of 100. Since this bonus is outside the fuzzy inference, it should be explained as a separate part of the assessment model.

---

## How to Use the Application

1. Make sure the active dataset file is in the same folder as `SCPK.py`.
2. Start the application with Streamlit.
3. Choose Mamdani, Sugeno, or Tsukamoto in the sidebar.
4. Open the **Admin Settings** tab.
5. Choose the numeric columns that will be used as assessment criteria.
6. Set the direction and number of categories for each criterion.
7. Review the membership function preview and the generated rules.
8. Apply the settings.
9. Enter the student's details and criterion values in the sidebar, then select **Calculate Eligibility**.
10. Review the score, decision, membership degrees, charts, statistics, and ranking in the available tabs.

---

## Dataset

The main application reads the dataset from this file:

```text
Student_performance_data_.csv
```

The file must be in the same folder as `SCPK.py`. The file name is set in the `CSV_PATH` variable in the application.

The repository also contains this file:

```text
Student_performance_data _.csv
```

Note that the second file has a space before `.csv`. It is used by the experiment notebook (`testing.ipynb`). The main application reads the file **without a space** before `.csv`.

### Use Another Dataset

To use a different dataset in the current version:

1. Prepare a CSV file with clear column names in the first row.
2. Make sure the columns you want to use as criteria contain valid numeric values.
3. Make a backup of the original dataset.
4. Replace the active file with a file named exactly `Student_performance_data_.csv`, or update `CSV_PATH` in `SCPK.py`.
5. Restart the application and review the detected columns, value ranges, assessment directions, membership functions, and decision rules.

The application can select numeric columns from the active file, but it does not yet support uploading a dataset directly through the browser.

---

## Technology and Dependencies

The main application uses:

- **Python** — the programming language;
- **Streamlit** — the application interface;
- **NumPy** — numeric operations and support for visualizations;
- **Pandas** — reading, processing, and displaying dataset records;
- **Plotly** — interactive charts and visualizations.

The `requirements_SCPK.txt` file also lists **scikit-fuzzy** for experiments in `testing.ipynb`. The `SCPK.py` application uses its own internal fuzzy functions for the inference methods.

The required package versions are listed in `requirements_SCPK.txt`.

---

## Installation and Setup

### Requirements

- Python 3.10 or newer;
- pip;
- an internet connection to download the required packages during the first installation.

### 1. Clone the Repository

```bash
git clone https://github.com/HandhikaPutra-099/DSS-Scholarship-Eligibility-System.git
cd DSS-Scholarship-Eligibility-System
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements_SCPK.txt
```

### 5. Run the Application

```bash
python -m streamlit run SCPK.py
```

Streamlit will show the local application address in the terminal and usually open it in a browser. If the browser does not open automatically, copy the local address shown in the terminal.

To stop the application, press `Ctrl + C` in the terminal.

---

## Repository Structure

```text
DSS-Scholarship-Eligibility-System/
├── SCPK.py
├── requirements_SCPK.txt
├── Student_performance_data_.csv
├── Student_performance_data _.csv
├── testing.ipynb
└── README.md
```

| File | Description |
|---|---|
| `SCPK.py` | Streamlit application, including the interface and internal fuzzy engine. |
| `requirements_SCPK.txt` | List of Python dependencies. |
| `Student_performance_data_.csv` | Dataset used by the main application. |
| `Student_performance_data _.csv` | Dataset used in the experiment notebook. |
| `testing.ipynb` | Notebook for dataset exploration, the initial model, and the reference set of 27 scholarship rules. |
| `README.md` | Project documentation. |

---

## Model Configuration

### Reference Scholarship Model

When the following three criteria are selected with the required settings, the application uses the reference model:

- `GPA`;
- `Absences`;
- `StudyTimeWeekly`.

This model uses 27 rules from `testing.ipynb`. Two combinations from the older application file were updated to match the notebook:

- High GPA + Many Absences + Enough Study Time → Considered;
- High GPA + Many Absences + Much Study Time → Considered.

### Other Variable Settings

If users choose a different set of criteria, the application creates initial rules using the *equal-weight* approach. This approach gives the same ordinal weight to each criterion based on its category order and assessment direction.

These automatically generated rules are only a starting point. Users should review each rule and check whether it matches the scholarship policy. The rules should also be reviewed by someone who understands the assessment criteria.

---

## Limitations and Method Notes

1. **A score does not prove accuracy.** A correct fuzzy formula does not automatically mean that the result matches real scholarship eligibility.
2. **Automatic rules are not machine learning results.** The *equal-weight* rule generator uses category order and equal weights. It does not learn rules from the dataset.
3. **The reference model has a specific purpose.** The 27 rules were created for GPA, Absences, and StudyTimeWeekly. Do not use them with other criteria unless suitable rules have been designed.
4. **Sugeno constants are model settings.** The constants need a clear reason and should be tested to see how they affect the results.
5. **Activity bonuses are separate from fuzzy inference.** They are not part of the fuzzy method itself and should be explained separately.
6. **The sample dataset is not a scholarship ground-truth dataset.** The `GradeClass` column describes academic performance. It is not a label showing whether a student received or was rejected for a scholarship. It cannot be used directly to claim that the scholarship decisions are accurate.
7. **Administrative checks are still needed.** The application results should be treated as recommendations, not automatic official decisions.

---

## Data Privacy and Security

- Do not add personal student data to a public repository unless you have the proper permission and a valid reason to share it.
- Use anonymized or synthetic data for public examples.
- The application saves added or deleted records to the local CSV file used as the active dataset. These changes may be uploaded if the CSV file is tracked by Git and included in a commit.
- Before pushing changes to GitHub, run `git status` and make sure that private or working datasets are not included in the commit.
- The current application does not provide user login or separate administrator and user roles. Do not expose it to a public network for real use without adding suitable security controls.

---

## References

### Notebook and Reference Model

- `testing.ipynb` — the notebook included in this repository. It is the reference for the membership function settings and the 27 rules in the scholarship model.

### Method Implementation References

- [FuzZEK — Sugeno](https://github.com/zekkelar/FuzZEK) — an example of using crisp/constant outputs in a Sugeno model. SCPK does not directly copy that repository's settings.
- [SpotWiseFuzzyTsukamoto](https://github.com/mnbls/SpotWiseFuzzyTsukamoto) — an example of the MIN operator for AND, monotonic output functions, inverse calculation of the z value, and weighted average. The rules for the repository's original domain are not used for scholarship assessment.

---

## License

This repository does not currently include a license file. The rights to use, change, and share the code have not been formally defined. Add a suitable `LICENSE` file before describing this project as open source.

---

**Repository:** [HandhikaPutra-099/DSS-Scholarship-Eligibility-System](https://github.com/HandhikaPutra-099/DSS-Scholarship-Eligibility-System)
