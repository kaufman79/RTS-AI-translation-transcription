from flask import Flask, render_template, request, jsonify, session
import whisper
import ollama
import os
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'mp4', 'm4a', 'flac'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Transcribe audio
        model = whisper.load_model("base")
        result = model.transcribe(filepath)
        
        # Store transcription in session
        session['transcription'] = result["text"]
        
        return jsonify({
            'transcription': result["text"],
            'status': 'success'
        })
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/translate', methods=['POST'])
def translate_text():
    data = request.json
    text = data.get('text', session.get('transcription', ''))
    target_language = data.get('target_language', 'Spanish')
    
    if not text:
        return jsonify({'error': 'No text to translate'}), 400
    
    prompt = f"Translate the following theological lecture text to {target_language}. Maintain theological terminology accuracy and context:\n\n{text}"
    
    try:
        response = ollama.chat(model='llama3.2', messages=[
            {'role': 'user', 'content': prompt}
        ])
        
        translation = response['message']['content']
        
        return jsonify({
            'translation': translation,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({'error': f'Translation failed: {str(e)}'}), 500

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    context = session.get('transcription', '')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    prompt = f"""You are an AI assistant helping with theological lecture content. 
    
    Context from lecture transcription:
    {context}
    
    User question: {user_message}
    
    Please provide a helpful response based on the lecture content."""
    
    try:
        response = ollama.chat(model=os.getenv('OLLAMA_MODEL', 'llama3.1:8b'), messages=[
            {'role': 'user', 'content': prompt}
        ])
        
        reply = response['message']['content']
        
        return jsonify({
            'reply': reply,
            'status': 'success'
        })
    except Exception as e:
        logger.error(f"Chat failed: {str(e)}")
        return jsonify({'error': f'Chat failed: {str(e)}'}), 500

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)