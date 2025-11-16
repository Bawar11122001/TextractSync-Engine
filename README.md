TextractSync Engine is a high-performance document processing system built using Python and Amazon Textract. The solution extracts structured information from invoices, receipts, and multi-page PDFs synchronously, ensuring real-time data availability with minimal latency. It leverages Textract’s AnalyzeExpense and AnalyzeDocument APIs to capture summary fields, line items, and query-based values with high accuracy. The engine also performs dynamic PDF page splitting, intelligent field mapping, and automated data enrichment, making it ideal for financial, procurement, and document-automation workflows.

Key Contributions:

1. Developed a synchronous document processing workflow using Amazon Textract, Python, and PyPDF2.

2. Implemented real-time extraction of invoice fields, line items, and custom query responses (PO, order numbers, customer info, etc.).

3. Added a dynamic PDF pre-processing pipeline using page-level splitting for better accuracy.

4. Designed structured output mapping for seamless integration with downstream applications (JSON, DB, APIs).

5. Improved system reliability with robust error handling, validation, and modular code design.

6. Achieved accurate text extraction from noisy, scanned, and low-quality PDF documents using Textract’s advanced ML models.
