# PDF Data Extractor

A Python tool for extracting text, metadata, and structured data from PDF files.

## Features

- Extract raw text from PDFs
- Extract PDF metadata (author, creator, creation date, etc.)
- Extract structured data using regex patterns
- Simple table extraction
- Save results in multiple formats (JSON, CSV, Excel)

## Installation

1. Clone this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Command Line

```bash
python pdf_extractor.py path/to/your/file.pdf [--output-dir OUTPUT_DIR] [--format {json,csv,excel}]
```

**Options:**
- `pdf_path`: Path to the PDF file to process (required)
- `--output-dir`: Directory to save output files (default: 'output')
- `--format`: Output format - 'json', 'csv', or 'excel' (default: 'json')

### Python API

```python
from pdf_extractor import PDFDataExtractor, process_pdf

# Basic usage
extractor = PDFDataExtractor('path/to/your/file.pdf')
text = extractor.extract_text()
metadata = extractor.extract_metadata()
tables = extractor.extract_tables()
structured_data = extractor.extract_structured_data()

# Or use the convenience function
result = process_pdf('path/to/your/file.pdf', output_dir='output', format='json')
```

## Output

### JSON Output
When using JSON format, the output will include:
- `metadata`: PDF document metadata
- `text`: Extracted text content
- `structured_data`: Extracted structured data (emails, phone numbers, dates, etc.)
- `tables_count`: Number of tables found in the document

### CSV/Excel Output
For CSV and Excel formats, only the structured data will be saved in a tabular format.

## Customization

You can customize the data extraction by providing your own schema:

```python
custom_schema = {
    "invoice_number": r'Invoice\s*#?\s*([A-Z0-9-]+)',
    "total_amount": r'Total.*?\$([\d,]+\.[\d]{2})',
    # Add more patterns as needed
}

extractor = PDFDataExtractor('invoice.pdf')
data = extractor.extract_structured_data(schema=custom_schema)
```

## Dependencies

- PyPDF2 - PDF processing
- pandas - Data manipulation and export
- python-dotenv - Environment variable management
- openai - For potential future AI-powered extraction
- pdf2image - For OCR capabilities (optional)
- pytesseract - For OCR text recognition (optional)

## License

This project is open source and available under the [MIT License](LICENSE).
