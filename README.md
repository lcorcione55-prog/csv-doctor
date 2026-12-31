# csv-doctor

Clean messy CSV files without touching the original.

## Use

Needs Python 3.8 or newer. No packages to install.

```
python csv_doctor.py messy.csv
```
Trims spaces, drops blank and repeated rows, evens out row lengths and saves UTF-8. Use `--keep-duplicates` for data where identical rows are real, such as transactions.
