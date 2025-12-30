#!/bin/bash

# Download CVF conference HTML files for 2020-2024 (skips 2025)
# Usage: ./download_conferences.sh

# Check if wget is installed
if ! command -v wget &> /dev/null; then
    echo "Error: wget is not installed. Please install it first:"
    echo "  macOS: brew install wget"
    echo "  Linux: sudo apt-get install wget"
    exit 1
fi

BASE_URL="https://openaccess.thecvf.com"
CONFERENCES_DIR="Conferences"

# Years to download: 2020-2024 (skip 2025 as it's already downloaded)
START_YEAR=2020
END_YEAR=2024

# Conferences to download
CONFERENCES=("CVPR" "ICCV" "WACV")

# Create conferences directory if it doesn't exist
mkdir -p "$CONFERENCES_DIR"

echo "Downloading conferences from $START_YEAR to $END_YEAR (skipping 2025)..."
echo ""

for conf in "${CONFERENCES[@]}"; do
    for year in $(seq $START_YEAR $END_YEAR); do
        # Skip if year doesn't exist for certain conferences (e.g., ICCV is every 2 years)
        # But we'll try anyway and let wget handle 404s
        
        # Format: CVPR20.html, ICCV21.html, etc.
        year_short="${year:2:2}"
        html_filename="${conf}${year_short}.html"
        html_path="${CONFERENCES_DIR}/${html_filename}"
        
        # Skip if already downloaded
        if [ -f "$html_path" ]; then
            echo "✓ ${conf} ${year} already exists, skipping..."
            continue
        fi
        
        # Construct URLs to try (some conferences use ?day=all parameter)
        urls=("${BASE_URL}/${conf}${year}?day=all" "${BASE_URL}/${conf}${year}")
        
        echo "Downloading ${conf} ${year}..."
        
        # Download only the HTML file (no associated files/folders)
        # --output-document: save with specific filename
        # --no-check-certificate: skip SSL certificate check if needed
        # --quiet: reduce output, but we'll show errors
        
        success=false
        for url in "${urls[@]}"; do
            echo "  Trying: $url"
            
            wget_output=$(wget \
                --output-document="$html_path" \
                --user-agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
                --wait=1 \
                --tries=2 \
                "$url" 2>&1)
            
            wget_exit_code=$?
            
            # Check if download was successful
            if [ $wget_exit_code -eq 0 ] && [ -f "$html_path" ]; then
                success=true
                break
            fi
        done
        
        # Report result
        if [ "$success" = true ] && [ -f "$html_path" ]; then
            echo "  ✓ Successfully downloaded ${conf} ${year}"
        else
            # Check if it's a 404
            if echo "$wget_output" | grep -q "404"; then
                echo "  ✗ ${conf} ${year} not found (404 - may not exist for this year)"
            else
                echo "  ✗ Failed to download ${conf} ${year}"
            fi
        fi
        
        echo ""
        
        # Be polite - wait between downloads
        sleep 1
    done
done

echo "Done! All conferences downloaded to $CONFERENCES_DIR/"

