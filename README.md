# Invoicer

Streamlit app for ZUGFeRD (hybrid PDF) and XRechnung (XML) invoices with login,
Cloudflare R2 storage and a CSV index for analyses.

## Quick start

```bash
pip install -r requirements-dev.txt
python scripts/hash_password.py          # copy the hash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # fill in
streamlit run app.py
```

Without R2 credentials the app stores everything in `./data` (local development only).

## Storage layout (R2 bucket)

```
index/invoices.csv                CSV for analyses (one row per invoice)
invoices/<number>/invoice.json    source of truth
invoices/<number>/invoice.pdf     ZUGFeRD PDF (XML embedded) or visual copy
invoices/<number>/invoice.xml     CII XML (EN 16931 / XRechnung 3.0)
meta/profile.json, meta/customers.json
```

## Hosting (free)

Streamlit Community Cloud: connect the repo, paste the secrets under
*Advanced settings*. Keep the bucket private. Validate generated XML with the
KoSIT validator before sending invoices to public authorities.

## CI

`ruff check .` and `pytest` run on every push (`.github/workflows/ci.yml`).
