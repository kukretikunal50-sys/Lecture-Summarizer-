
# Study-Buddy: AI-Powered Lecture Summarizer

Study-Buddy is an AI-powered web application that transforms lecture PDFs into easy-to-understand study materials. It helps students study more efficiently by automatically generating summaries, key points, interactive flashcards, and multiple-choice quizzes.

## Features

- **PDF Text Extraction:** Extracts text from uploaded lecture PDFs.
- **AI-Generated Summaries:** Creates concise summaries of lecture content.
- **Key Points:** Identifies important concepts and information.
- **Interactive Flashcards:** Generates flashcards for active learning, with options to navigate and generate fresh cards.
- **MCQ Quiz:** Creates multiple-choice questions with scoring, feedback, and answer review.
- **PDF Export:** Download generated summaries and key points as PDF files.

## Technologies Used

- Python
- Streamlit
- Groq API
- pdfplumber
- ReportLab
- python-dotenv
- Markdown
- BeautifulSoup4

## Project Structure

```text
Study-Buddy/
├── .streamlit/
│   └── config.toml
├── app.py
├── ai_generator.py
├── pdf_processor.py
├── pdf_exporter.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/kukretikunal50-sys/Lecture-Summarizer.git
cd Lecture-Summarizer
```

### 2. Create a virtual environment

```bash
python -m venv project
```

### 3. Activate the virtual environment

For Windows PowerShell:

```powershell
.\project\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure your API key

Create a `.env` file in the project root directory and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Never share or upload your actual API key.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your web browser.

## How It Works

1. Upload a lecture PDF.
2. Extract its text.
3. Generate study materials using the Groq API.
4. Review the summary and key points.
5. Study using interactive flashcards.
6. Attempt the MCQ quiz and review your results.
7. Export summaries and key points as PDF files.

## Note

This application currently extracts selectable text from PDFs. Scanned PDFs requiring OCR are not supported by the current implementation.

## Author

**Kunal Kukreti**

