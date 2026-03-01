# parquet-data-explorer

Lightweight GUI tool to browse and preview Parquet files.
Browse a directory, select any `.parquet` file, and inspect its
contents in a scrollable table — no command line required.

## Usage

```bash
pip install pandas pyarrow
python parquet_explorer.py
```

## Features

- Recursive directory scan for `.parquet` files
- Tabular preview (up to 200 rows)
- Scrollable file list + data table
- Status bar with row count

## Requirements

| Package     | Purpose                |
|-------------|------------------------|
| Python 3.8+ | Runtime                |
| `pandas`    | DataFrame handling     |
| `pyarrow`   | Parquet file reading   |
| `tkinter`   | GUI (stdlib, built-in) |

Install dependencies:

```bash
pip install pandas pyarrow
```

## Note

`pandas` and `pyarrow` are the **only** external dependencies.
A clear error dialog is shown if they are missing.

## License

MIT License

 