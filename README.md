# PURPLEX MLB — Streamlit Website

A Streamlit recreation of the PURPLEX MLB matchup board.

## Included

- Responsive wide table matching the reference layout
- Purple title banner
- Team-specific cell colors
- Green/red/neutral signal cells
- CSV upload in the sidebar
- Downloadable CSV template
- Sample matchup slate already loaded

## Run locally

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Put it on GitHub

1. Create an empty GitHub repository.
2. Upload all files from this project.
3. Commit the files to the `main` branch.

## Deploy on Streamlit Community Cloud

1. Sign in to Streamlit Community Cloud with GitHub.
2. Choose **Create app**.
3. Select the repository and `main` branch.
4. Set the main file to `app.py`.
5. Deploy.

## CSV format

Required columns:

- `Away`
- `Away Power`
- `Away Vision`
- `Away Pitcher`
- `Time`
- `Home`
- `Home Power`
- `Home Vision`
- `Home Pitcher`
- `Moneyline`

Optional exact-color columns:

- `Away Power Status`
- `Away Vision Status`
- `Away Pitcher Status`
- `Home Power Status`
- `Home Vision Status`
- `Home Pitcher Status`

Each status can be `good`, `bad`, or `neutral`.

When the optional columns are omitted, the app automatically assigns colors using simple fallback rules.
