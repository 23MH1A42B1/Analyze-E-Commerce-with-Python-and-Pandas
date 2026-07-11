# Analyze E-Commerce A/B Test Results for Checkout Optimization

## Overview

This project analyzes the results of an A/B test conducted on a new e-commerce checkout page design. The goal is to determine if the new design significantly reduces cart abandonment and increases Average Order Value (AOV), and to provide a data-backed recommendation on whether to launch the design.

## Structure

- `data/`: Contains mock datasets (users, sessions, conversions).
- `notebooks/`: Contains the Jupyter notebook `analysis.ipynb` with all EDA and statistical tests.
- `scripts/`: Scripts to generate mock data.
- `src/`: Source code for the interactive Streamlit dashboard.
- `reports/`: Final business recommendation report.
- `requirements.txt`: Python dependencies.

## Setup Instructions

1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment: `.\venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
4. Install dependencies: `pip install -r requirements.txt`
5. Run data generation: `python scripts/generate_mock_data.py`
6. Run Jupyter Notebook: `jupyter notebook notebooks/analysis.ipynb`
7. Run the Dashboard: `streamlit run src/app.py`

## Executive Summary

The analysis evaluates the impact of a new checkout design. We perform A/A randomization checks, SRM checks, and rigorous hypothesis testing (Z-tests for conversion, t-tests/Mann-Whitney for AOV). Furthermore, we use power analysis and logistic regression to uncover heterogeneous treatment effects. The final recommendation is provided in `reports/final_recommendation.md`.
