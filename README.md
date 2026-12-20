# SCHEMATRIX

### Schema Migration & Breaking-Change Blast-Radius Mapper

**Analyze before you migrate. Understand before you deploy.**

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Framework-red)
![Tests](https://img.shields.io/badge/Tests-98%20Passed-brightgreen)
![Deployment](https://img.shields.io/badge/Deployment-Cloud-success)

## Overview

SCHEMATRIX is a database migration intelligence platform designed to help developers identify schema changes, detect potentially breaking modifications, visualize database dependencies, and assess the potential impact of migrations before deployment.

It transforms SQL schema definitions into actionable migration insights through an interactive, visually rich dashboard.

## Live Demo

[Launch SCHEMATRIX](https://schematrix-intelligence.streamlit.app)

## Problem Statement

Database schema migrations can introduce unexpected failures in dependent tables, views and applications.

Traditional schema comparison tools may identify structural differences without adequately communicating their cascading impact.

SCHEMATRIX addresses this challenge by combining schema comparison, dependency mapping, risk assessment and blast-radius analysis in a unified platform.

## Key Features

| Module | Functionality |
|---|---|
| Schema Parser | Extracts database objects and relationships from SQL definitions |
| Migration Comparison | Identifies added, removed and modified schema objects |
| Dependency Graph | Visualizes relationships between database objects |
| Breaking-Change Detection | Identifies potentially disruptive schema modifications |
| Migration Risk Intelligence | Evaluates migration risk and provides recommendations |
| Blast Radius Analysis | Calculates direct and indirect dependency impacts |
| Migration Command Center | Combines migration insights into a unified dashboard |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and analysis logic |
| Streamlit | Interactive web application |
| SQLGlot | SQL parsing |
| NetworkX | Dependency graph and impact analysis |
| Plotly | Interactive data visualization |
| Pandas | Data processing and reporting |
| CSS | Custom styling and animated backgrounds |
| Pytest | Automated testing |
| GitHub | Version control |
| Streamlit Community Cloud | Cloud deployment |

## System Architecture

```mermaid
flowchart TD
    A[Original and Proposed SQL Schemas] --> B[SQL Schema Parser]
    B --> C[Schema Comparison Engine]
    B --> D[Dependency Graph Engine]
    C --> E[Breaking-Change Detector]
    E --> F[Migration Risk Assessment]
    D --> G[Blast Radius Analyzer]
    C --> H[Migration Command Center]
    F --> H
    G --> H
    H --> I[Interactive Insights and Reports]
```

## How It Works

1. Upload SQL schema files, enter SQL manually or use sample schemas.
2. Parse the database objects and their relationships.
3. Compare original and proposed schema definitions.
4. Identify potentially breaking changes.
5. Evaluate migration risk.
6. Calculate the potential dependency impact.
7. Explore interactive visualizations and recommendations.

## Project Structure

```text
schematrix/
├── .streamlit/
├── assets/
├── pages/
├── sample_data/
├── src/
├── tests/
├── app.py
├── requirements.txt
└── README.md
```

## Local Installation

Clone the repository:

```bash
git clone https://github.com/ranaranjeetkulkarni-hp/schematrix.git
cd schematrix
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

Repository access is required if the repository is private.

## Testing

SCHEMATRIX has achieved 98 passing automated tests during development.

Run the test suite:

```bash
python -m pytest -v
```

## Innovation

- Unified database migration intelligence.
- Graph-based cascading dependency analysis.
- Explainable risk assessment.
- Interactive blast-radius visualization.
- Modern dashboards with page-specific animated backgrounds.
- Analysis of SQL definitions without requiring a live production database connection.

## Target Users

- Database administrators
- Software developers
- DevOps engineers
- Database architects
- Engineering teams
- Students and researchers

## Limitations

- Analysis depends on the completeness and accuracy of the supplied SQL schemas.
- Dependency impacts represent potential effects, not guaranteed runtime failures.
- SQL dialect and database object support depend on the implemented parser and analysis rules.
- External application dependencies may not be captured by SQL schema analysis alone.

## Future Scope

- CI/CD pipeline integration
- Live database connectivity
- Automated migration script generation
- Migration rollback planning
- Application-level dependency mapping
- Enterprise collaboration dashboards
- Historical migration risk tracking


## Project Vision

To make database migrations more predictable, explainable and reliable through intelligent structural analysis and dependency visualization.

---

**SCHEMATRIX — See the impact before it happens.**
