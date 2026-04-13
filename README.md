# Developer Environment Cost Estimator

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PyPI version](https://badge.fury.io/py/dev-env-cost-estimator.svg)](https://badge.fury.io/py/dev-env-cost-estimator)
[![GitHub stars](https://img.shields.io/github/stars/your-org/dev-env-cost-estimator?style=social)](https://github.com/your-org/dev-env-cost-estimator)

**Developer Environment Cost Estimator** (`dev-env-cost-estimator`) is a command-line utility designed to monitor local development resource usage and estimate equivalent cloud infrastructure costs. By bridging the gap between local development activity and cloud billing, it empowers DevOps engineers and engineering managers to optimize team spend and identify cost inefficiencies early in the development lifecycle.

## Features

- **Real-Time Monitoring**: Utilizes system-level monitoring to track CPU, RAM, and storage usage of active containers and processes.
- **Cloud Cost Mapping**: Translates local resource consumption into estimated cloud costs based on selected provider pricing models (AWS, GCP, Azure).
- **Environment Detection**: Automatically detects active development tools (Docker, Node, Python) and isolates their specific resource footprints.
- **Visual Reporting**: Generates rich, color-coded cost reports showing spend breakdown by service, container, and time period.
- **Optimization Advisory**: Analyzes usage patterns to suggest under-utilized resources or containers that can be scaled down.
- **Multi-Format Export**: Exports detailed cost data to CSV or JSON formats for integration with financial dashboards and BI tools.
- **Budget Alerts**: Triggers notifications via CLI or webhook when estimated costs exceed defined thresholds or detect unusual spikes.

## Installation

The package is available on PyPI. You can install it using `pip`:

```bash
pip install dev-env-cost-estimator
```

*Note: Ensure you are running Python 3.9 or higher.*

## Quick Start

Once installed, you can immediately start estimating costs for your current environment.

```bash
# Initialize cost estimation with AWS pricing