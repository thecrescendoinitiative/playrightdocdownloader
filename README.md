# playrightdocdownloader
Saves websites as PDF and renames them.

## 📄 Usage

1) Install dependencies:

```bash
python -m pip install -r requirements.txt
python -m playwright install
```

2) Run the downloader:

```bash
python download_bills.py --csv "AV Bill list - Cleaned Bills 3_8.csv" --outdir pdfs
```

The script will save files as:

```
{State}.{Cleaned Bill Number}.{Year}.pdf
```

Example:

```
AL.S309.2025.pdf
```
