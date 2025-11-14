import os
import json
import argparse
from pathlib import Path
from PyPDF2 import PdfReader
import pandas as pd
from pdf2image import convert_from_path
import pytesseract
from typing import Dict, List, Optional, Union

class PDFRecognizer:
    def __init__(self):
        """Initialize the PDF recognizer with default settings."""
        self.text = ""
        self.tables = []
        self.metadata = {}

    def extract_text(self, pdf_path: str) -> str:
        """Extract text from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text as a string
        """
        try:
            reader = PdfReader(pdf_path)
            self.text = ""
            self.metadata = reader.metadata
            
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    self.text += page_text + "\n\n"
            
            return self.text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text: {str(e)}")

    def extract_tables(self, pdf_path: str, pages: str = 'all') -> List[pd.DataFrame]:
        """Extract tables from a PDF file using OCR.
        
        Args:
            pdf_path: Path to the PDF file
            pages: Pages to process ('all' or specific pages like '1,2,3')
            
        Returns:
            List of extracted tables as pandas DataFrames
        """
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path)
            self.tables = []
            
            # Process each page
            for i, image in enumerate(images):
                if pages != 'all' and str(i + 1) not in pages.split(','):
                    continue
                    
                # Use pytesseract to extract text with layout information
                data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                
                # Simple table extraction (this is a basic implementation)
                # In a production environment, you might want to use a more sophisticated approach
                df = pd.DataFrame(data)
                
                # Filter out empty rows and columns
                df = df[df['conf'] > 0]  # Only keep confident detections
                if not df.empty:
                    self.tables.append(df)
            
            return self.tables
            
        except Exception as e:
            raise Exception(f"Error extracting tables: {str(e)}")

    def save_results(self, output_dir: str, format: str = 'json') -> None:
        """Save the extracted data to files.
        
        Args:
            output_dir: Directory to save the output files
            format: Output format ('json' or 'csv')
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # Save text
        with open(os.path.join(output_dir, 'extracted_text.txt'), 'w', encoding='utf-8') as f:
            f.write(self.text)
        
        # Save metadata
        with open(os.path.join(output_dir, 'metadata.json'), 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=4, default=str)
        
        # Save tables
        for i, table in enumerate(self.tables):
            output_file = os.path.join(output_dir, f'table_{i+1}.{format}')
            if format.lower() == 'json':
                table.to_json(output_file, orient='records', indent=4)
            else:  # default to CSV
                table.to_csv(output_file, index=False)

def main():
    parser = argparse.ArgumentParser(description='Extract text and tables from PDF files.')
    parser.add_argument('pdf_path', type=str, help='Path to the PDF file')
    parser.add_argument('--output-dir', type=str, default='output', 
                       help='Directory to save extracted data (default: output/)')
    parser.add_argument('--extract-tables', action='store_true',
                       help='Extract tables from the PDF (requires Tesseract OCR)')
    parser.add_argument('--pages', type=str, default='all',
                       help='Pages to process (e.g., "1,2,3" or "all" for all pages)')
    parser.add_argument('--format', type=str, choices=['json', 'csv'], default='json',
                       help='Output format for tables (default: json)')
    
    args = parser.parse_args()
    
    try:
        # Initialize the recognizer
        recognizer = PDFRecognizer()
        
        # Extract text
        print(f"Extracting text from {args.pdf_path}...")
        text = recognizer.extract_text(args.pdf_path)
        print(f"Extracted {len(text)} characters of text.")
        
        # Extract tables if requested
        tables = []
        if args.extract_tables:
            print("Extracting tables...")
            tables = recognizer.extract_tables(args.pdf_path, pages=args.pages)
            print(f"Extracted {len(tables)} tables.")
        
        # Save results
        print(f"Saving results to {args.output_dir}...")
        recognizer.save_results(args.output_dir, format=args.format)
        
        print("\nExtraction complete!")
        print(f"- Text saved to: {os.path.join(args.output_dir, 'extracted_text.txt')}")
        print(f"- Metadata saved to: {os.path.join(args.output_dir, 'metadata.json')}")
        if tables:
            print(f"- Tables saved to: {os.path.join(args.output_dir, 'table_*.')}{args.format}")
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
