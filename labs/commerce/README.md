# Commerce Lab — full-stack ecommerce reference

Standalone AI-assisted reference created for the portfolio, not an earlier client website. Python HTTP + SQLite in-memory backend, responsive HTML/CSS/JavaScript storefront, search, cart, server-side totals, stock reservation and retry-safe simulated checkout.

Run from this directory: `python server.py`, then open http://127.0.0.1:8082. Run tests: `python -m unittest -v`.

Prices are integer paise; checkout validates quantities and stock within one transaction. The database resets on restart. No real payments, authentication, shipping, customer data or production deployment. Local only.
