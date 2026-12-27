# Python Mini Projects

[![Python Tests](https://github.com/nakshatrasaravanan/python-mini-projects/actions/workflows/tests.yml/badge.svg)](https://github.com/nakshatrasaravanan/python-mini-projects/actions/workflows/tests.yml)

A collection of practical, zero-cost Python tools designed around real digital-work workflows.

The repository is built using a simple principle:

**Find a real workflow problem → build a small useful tool → test it → document it → make it usable.**

## Projects

### 1. Expense Tracker

A simple command-line expense tracker that records expenses and calculates totals.

File: `expense_tracker.py`

### 2. Client Delivery Pack

An offline client-delivery utility that turns a finished delivery folder into a structured handover package.

File: `client_delivery_pack.py`

It generates:

- `delivery_manifest.csv` — file inventory with category, size, and SHA-256 hash
- `handover.md` — client-facing handover record and verification checklist
- `client_message.txt` — ready-to-send delivery message

It also flags filenames that may contain sensitive material, such as environment files, credentials, tokens, or private keys.

## Run

### Expense Tracker

```bash
python expense_tracker.py
```

### Client Delivery Pack

```bash
python client_delivery_pack.py --folder ./final_delivery --client "Client Name" --project "Project Name"
```

Optional output folder:

```bash
python client_delivery_pack.py --folder ./final_delivery --client "Client Name" --project "Project Name" --output ./client_delivery_pack
```

## Testing

Tests use Python's built-in `unittest` framework.

```bash
python -m unittest discover -s tests -v
```

## Requirements

- Python 3
- Standard library only
- No paid software
- No third-party Python packages required

## Repository Structure

```text
python-mini-projects/
│
├── README.md
├── expense_tracker.py
├── client_delivery_pack.py
└── tests/
    └── test_client_delivery_pack.py
```

## Purpose

These projects are developed as practical digital-work utilities rather than as a collection of generic coding exercises.


## Service Use

The Client Delivery Pack can be used as part of a small digital-service workflow to prepare and verify final client deliveries before handover.

The repository itself is free to use and requires no paid Python packages.


## Business Workspace

The `business/` directory contains the operating documents for the standalone digital-work system:

- Services and launch pricing
- Client intake and workflow
- Payment policy
- Outreach templates
- Portfolio copy
- Pricing research

## Portfolio

The static portfolio is in `docs/` and includes the public site plus the zero-cost enquiry page.

When GitHub Pages is enabled, the site is designed to publish from the `docs/` content through the included deployment workflow.
