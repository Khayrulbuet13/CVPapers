# CV Papers Repository

Download and organize CV conference papers with abstracts and paper details.

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Install wget (for downloading HTML files)
# macOS:
brew install wget
# Linux:
sudo apt-get install wget
```

## Usage

### 1. Download HTML Files

Download conference HTML files (2020-2024):

```bash
./download_conferences.sh
```

Files are saved to `Conferences/` with format: `CVPR20.html`, `ICCV21.html`, etc.

### 2. Generate Markdown Files

Process papers and generate markdown:

```bash
python main.py --conference CVPR --year 2025
python main.py --conference ICCV --year 2025
python main.py --conference WACV --year 2025
```

Options:
- `--conference`: CVPR, ICCV, or WACV
- `--year`: Conference year (e.g., 2025)
- `--limit N`: Limit to first N papers (for testing)

Output files are saved to `output/CVPR25.md`, `output/ICCV25.md`, etc.

