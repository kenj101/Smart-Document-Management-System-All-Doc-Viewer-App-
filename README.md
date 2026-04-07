# Smart Document Management, Analysis and Conversion System

A comprehensive Flask-based web application for managing, viewing, searching, analyzing, and converting documents. Includes a complete React Native Android app conversion guide.

## Features

- **Document Upload**: Support for PDF, DOCX, TXT, XLSX files with real-time progress tracking
- **Document Viewer**: View PDFs and text files with analysis capabilities
- **Document Search**: Full-text search across documents
- **Document Analysis**: AI-powered summarization and keyword extraction using NLTK
- **Document Conversion**: Convert between PDF, DOCX, and TXT formats with progress indicators
- **Dashboard**: Overview of documents and activities with statistics
- **Progress Tracking**: Visual progress bars for uploads and conversions
- **Mobile Ready**: Complete React Native Android app conversion guide included

## Installation

1. Clone or download the project files.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open your browser and go to `http://127.0.0.1:5000/`

## Usage

- **Upload documents** via the "Upload" button with real-time progress tracking
- **View documents** by clicking on them in the library
- **Search for documents** using the search bar
- **Convert documents** from the Convert tab with progress indicators
- **Analyze documents** in the Viewer tab (summary, keywords, metadata)

## API Endpoints

- `GET /`: Main dashboard
- `POST /upload`: Upload a file (with progress tracking)
- `GET /documents`: Get list of documents
- `GET /view/<doc_id>`: View a document
- `POST /convert/<doc_id>`: Convert a document (with progress simulation)
- `GET /analyze/<doc_id>`: Analyze a document (NLTK-based)
- `GET /search`: Search documents
- `GET /download/<doc_id>`: Download a document

## Project Structure

```
Document management system/
├── app.py                    # Flask backend application
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── REACT_NATIVE_GUIDE.md     # Complete React Native Android conversion guide
├── .gitignore               # Git ignore rules
├── templates/
│   ├── index.html           # Main SPA interface
│   └── viewer.html          # Document viewer page
└── uploads/                 # Uploaded documents (gitignored)
```

## React Native Android App

A complete conversion guide for building a React Native Android app is included in `REACT_NATIVE_GUIDE.md`. The guide covers:

- Project setup and architecture
- Screen-by-screen component implementation
- API integration with the Flask backend
- Redux state management
- Progress tracking for mobile
- APK building and deployment

**Timeline**: ~14-22 hours for complete mobile app development

## Technologies Used

### Backend
- **Flask**: Web framework
- **PyMuPDF (fitz)**: PDF text extraction
- **pdf2docx**: PDF to DOCX conversion
- **NLTK**: Natural language processing for analysis
- **Werkzeug**: Secure file handling

### Frontend
- **HTML5/CSS3**: Responsive web interface
- **Vanilla JavaScript**: Interactive functionality
- **Poppins Font**: Modern typography
- **XMLHttpRequest**: Real-time progress tracking

### Mobile (Guide Included)
- **React Native**: Cross-platform mobile framework
- **Redux**: State management
- **Axios**: HTTP client
- **React Navigation**: App navigation

## Future Enhancements

- User authentication and authorization
- Database integration (SQLite/PostgreSQL)
- Advanced AI analysis (sentiment, entity recognition)
- Cloud storage integration
- Batch processing capabilities
- Real-time collaboration features
- Mobile app deployment to app stores

## Academic Project Information

This project was developed as a final-year academic project demonstrating:
- Full-stack web development
- Document processing technologies
- API design and implementation
- Mobile app development concepts
- Progress tracking and user experience
- Cross-platform compatibility

## License

This project is open-source and available under the MIT License.
- Advanced NLP features
- React Native mobile app

## Technologies Used

- Flask (Backend)
- HTML/CSS/JavaScript (Frontend)
- PyMuPDF (PDF processing)
- pdf2docx (PDF to DOCX conversion)
- NLTK (Text analysis)