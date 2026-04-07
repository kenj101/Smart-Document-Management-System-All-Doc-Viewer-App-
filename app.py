from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import uuid
from werkzeug.utils import secure_filename
import fitz  # PyMuPDF for PDF handling
from pdf2docx import Converter
import docx
from docx.shared import Inches
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from collections import Counter
import re

# Download NLTK data if not present
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx', 'txt', 'xlsx'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# In-memory storage for documents (for demo; use database in production)
documents = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = str(uuid.uuid4()) + '_' + filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Extract metadata
        file_size = os.path.getsize(file_path)
        file_type = filename.rsplit('.', 1)[1].lower()
        
        doc = {
            'id': str(uuid.uuid4()),
            'filename': filename,
            'unique_filename': unique_filename,
            'file_path': file_path,
            'file_type': file_type,
            'file_size': file_size,
            'tags': []
        }
        documents.append(doc)
        return jsonify({'message': 'File uploaded successfully', 'doc': doc}), 200
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/documents')
def get_documents():
    return jsonify(documents)

@app.route('/view/<doc_id>')
def view_document(doc_id):
    doc = next((d for d in documents if d['id'] == doc_id), None)
    if not doc:
        return jsonify({'error': 'Document not found'}), 404
    
    try:
        if doc['file_type'] == 'pdf':
            # Extract text for viewing
            with fitz.open(doc['file_path']) as pdf:
                text = ''
                for page in pdf:
                    text += page.get_text()
            return jsonify({'content': text[:2000]})  # Return first 2000 chars
        elif doc['file_type'] == 'txt':
            with open(doc['file_path'], 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            return jsonify({'content': content[:2000]})
        elif doc['file_type'] == 'docx':
            doc_obj = docx.Document(doc['file_path'])
            text = '\n'.join([para.text for para in doc_obj.paragraphs])
            return jsonify({'content': text[:2000]})
        else:
            return jsonify({'content': 'Preview not available for this file type.'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/convert/<doc_id>', methods=['POST'])
def convert_document(doc_id):
    doc = next((d for d in documents if d['id'] == doc_id), None)
    if not doc:
        return jsonify({'error': 'Document not found'}), 404
    
    try:
        target_format = request.json.get('target_format', 'docx')
        
        # PDF to DOCX conversion
        if doc['file_type'] == 'pdf' and target_format == 'docx':
            output_filename = doc['unique_filename'].replace('.pdf', '.docx')
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
            try:
                cv = Converter(doc['file_path'])
                cv.convert(output_path, start=0, end=None)
                cv.close()
            except Exception as e:
                return jsonify({'error': f'PDF conversion failed: {str(e)}'}), 400
            
            new_doc = {
                'id': str(uuid.uuid4()),
                'filename': doc['filename'].replace('.pdf', '.docx'),
                'unique_filename': output_filename,
                'file_path': output_path,
                'file_type': 'docx',
                'file_size': os.path.getsize(output_path),
                'tags': doc['tags']
            }
            documents.append(new_doc)
            return jsonify({'message': 'Conversion successful', 'doc': new_doc}), 200
        
        # PDF/DOCX to TXT conversion
        elif (doc['file_type'] in ['pdf', 'docx']) and target_format == 'txt':
            output_filename = doc['unique_filename'].rsplit('.', 1)[0] + '.txt'
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
            
            text = ''
            if doc['file_type'] == 'pdf':
                try:
                    with fitz.open(doc['file_path']) as pdf:
                        for page in pdf:
                            text += page.get_text()
                except Exception as e:
                    return jsonify({'error': f'PDF reading failed: {str(e)}'}), 400
            elif doc['file_type'] == 'docx':
                try:
                    doc_obj = docx.Document(doc['file_path'])
                    text = '\n'.join([para.text for para in doc_obj.paragraphs])
                except Exception as e:
                    return jsonify({'error': f'DOCX reading failed: {str(e)}'}), 400
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            new_doc = {
                'id': str(uuid.uuid4()),
                'filename': doc['filename'].rsplit('.', 1)[0] + '.txt',
                'unique_filename': output_filename,
                'file_path': output_path,
                'file_type': 'txt',
                'file_size': os.path.getsize(output_path),
                'tags': doc['tags']
            }
            documents.append(new_doc)
            return jsonify({'message': 'Conversion successful', 'doc': new_doc}), 200
        
        else:
            return jsonify({'error': f'Conversion from {doc["file_type"]} to {target_format} is not supported'}), 400
    
    except Exception as e:
        return jsonify({'error': f'Conversion error: {str(e)}'}), 500

@app.route('/analyze/<doc_id>')
def analyze_document(doc_id):
    doc = next((d for d in documents if d['id'] == doc_id), None)
    if not doc:
        return jsonify({'error': 'Document not found'}), 404
    
    try:
        text = ''
        if doc['file_type'] == 'pdf':
            with fitz.open(doc['file_path']) as pdf:
                for page in pdf:
                    text += page.get_text()
        elif doc['file_type'] == 'txt':
            with open(doc['file_path'], 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
        elif doc['file_type'] == 'docx':
            doc_obj = docx.Document(doc['file_path'])
            text = '\n'.join([para.text for para in doc_obj.paragraphs])
        else:
            return jsonify({'error': 'Analysis not supported for this file type'}), 400
        
        # Basic summarization (first 3 sentences)
        sentences = sent_tokenize(text) if text else []
        summary = ' '.join(sentences[:3]) if sentences else 'No summary available.'
        
        # Keyword extraction
        words = word_tokenize(text.lower()) if text else []
        stop_words = set(stopwords.words('english'))
        filtered_words = [word for word in words if word.isalnum() and word not in stop_words]
        keywords = [word for word, _ in Counter(filtered_words).most_common(10)]
        
        return jsonify({
            'summary': summary,
            'keywords': keywords,
            'metadata': {
                'pages': max(1, len(sentences) // 10),
                'size': doc['file_size'],
                'type': doc['file_type']
            }
        })
    except Exception as e:
        return jsonify({'error': str(e), 'summary': 'Error analyzing document', 'keywords': [], 'metadata': {'pages': 0, 'size': doc['file_size'], 'type': doc['file_type']}}), 200

@app.route('/search')
def search_documents():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    
    results = []
    try:
        for doc in documents:
            text = ''
            try:
                if doc['file_type'] == 'pdf':
                    with fitz.open(doc['file_path']) as pdf:
                        for page in pdf:
                            text += page.get_text()
                elif doc['file_type'] == 'txt':
                    with open(doc['file_path'], 'r', encoding='utf-8', errors='ignore') as f:
                        text = f.read()
                elif doc['file_type'] == 'docx':
                    doc_obj = docx.Document(doc['file_path'])
                    text = '\n'.join([para.text for para in doc_obj.paragraphs])
                
                if query.lower() in text.lower():
                    # Find snippet around the query
                    start = max(0, text.lower().find(query.lower()) - 50)
                    end = min(len(text), text.lower().find(query.lower()) + len(query) + 50)
                    snippet = text[start:end]
                    
                    results.append({
                        'id': doc['id'],
                        'filename': doc['filename'],
                        'snippet': '...' + snippet + '...' if start > 0 or end < len(text) else snippet
                    })
            except Exception as e:
                print(f"Error searching in {doc['filename']}: {e}")
                continue
    except Exception as e:
        print(f"Search error: {e}")
    
    return jsonify(results)

@app.route('/download/<doc_id>')
def download_document(doc_id):
    doc = next((d for d in documents if d['id'] == doc_id), None)
    if not doc:
        return jsonify({'error': 'Document not found'}), 404
    return send_from_directory(app.config['UPLOAD_FOLDER'], doc['unique_filename'], as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)