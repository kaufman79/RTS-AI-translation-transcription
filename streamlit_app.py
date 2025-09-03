"""
RTS Lecture Translation - Streamlit Web App
AI-powered transcription and translation for theological seminaries
"""

import streamlit as st
import whisper
import ollama
import os
import tempfile
import time
import subprocess
from pathlib import Path
import json


# Page config
st.set_page_config(
    page_title="RTS Lecture Translation",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Force light theme
st.markdown("""
<meta name="color-scheme" content="light">
<style>
    /* Force light theme globally */
    :root { color-scheme: light only !important; }
    html { color-scheme: light !important; }
    body { color-scheme: light !important; }
    
    /* Override any dark mode selectboxes - MAXIMUM FORCE */
    div[data-testid="stSelectbox"] * {
        background-color: white !important;
        color: #333333 !important;
        border-color: #cccccc !important;
    }
    
    /* Even more aggressive */
    * {
        color-scheme: light !important;
    }
    
    /* Target everything that could be a selectbox */
    select, option, input, [role="combobox"], [role="listbox"], [role="option"] {
        background-color: white !important;
        color: #333333 !important;
    }
</style>
""", unsafe_allow_html=True)

# Custom CSS with RTS color scheme
st.markdown("""
<style>
    /* Main color variables */
    :root {
        --rts-red: #762123;
        --rts-grey: #B4A59F;
        --rts-white: #ffffff;
        --rts-dark-red: #5a1a1c;
        --rts-light-grey: #d4ccc7;
        --rts-button-bg: #EFE9E6;
        --rts-button-text: #6B1E20;
    }
    
    /* TEST: This should make sidebar background red if CSS is working */
    .stSidebar {
        border-left: 5px solid red !important;
    }
    
    /* FORCE selectboxes to white - nuclear option */
    div[data-testid="stSelectbox"],
    div[data-testid="stSelectbox"] > div,
    div[data-testid="stSelectbox"] > div > div,
    div[data-testid="stSelectbox"] > div > div > div,
    div[data-testid="stSelectbox"] div,
    div[data-testid="stSelectbox"] span,
    [data-baseweb="select"] div,
    [role="button"] {
        background-color: white !important;
        background: white !important;
        color: #333333 !important;
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        padding: 2rem 1rem;
        background: linear-gradient(135deg, var(--rts-red) 0%, var(--rts-dark-red) 100%);
        color: var(--rts-white);
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 12px rgba(118, 33, 35, 0.3);
    }
    
    .main-header h1 {
        margin: 0;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1.1rem;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: var(--rts-light-grey);
    }
    
    /* Button styling */
    /* Button styling - new color scheme */
    .stButton > button {
        background-color: var(--rts-button-bg);
        color: var(--rts-button-text);
        border: 2px solid var(--rts-button-text);
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background-color: var(--rts-button-text);
        color: var(--rts-button-bg);
        box-shadow: 0 4px 8px rgba(107, 30, 32, 0.3);
        transform: translateY(-1px);
    }
    
    /* Primary button (type="primary") */
    .stButton > button[kind="primary"] {
        background-color: var(--rts-red);
        border: 2px solid var(--rts-red);
        color: var(--rts-white);
    }
    
    .stButton > button[kind="primary"]:hover {
        background-color: var(--rts-dark-red);
        border-color: var(--rts-dark-red);
    }
    
    /* Secondary button styling */
    .stButton > button[kind="secondary"] {
        background-color: var(--rts-button-bg);
        color: var(--rts-button-text);
        border: 2px solid var(--rts-button-text);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: var(--rts-grey);
        color: var(--rts-white);
        border-radius: 8px 8px 0 0;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        border: none;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: var(--rts-red);
        color: var(--rts-white);
    }
    
    /* Text areas and inputs */
    .stTextArea > div > div > textarea {
        font-family: 'Courier New', monospace;
        background-color: var(--rts-white);
        border: 2px solid var(--rts-light-grey);
        border-radius: 8px;
    }
    
    .stTextArea > div > div > textarea:focus {
        border-color: var(--rts-red);
        box-shadow: 0 0 0 2px rgba(118, 33, 35, 0.2);
    }
    
    .stTextInput > div > div > input {
        border: 2px solid var(--rts-light-grey);
        border-radius: 8px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--rts-red);
        box-shadow: 0 0 0 2px rgba(118, 33, 35, 0.2);
    }
    
    /* Simple selectbox styling */
    .stSelectbox select,
    .stSelectbox div {
        background: white !important;
        color: #333 !important;
    }
    
    /* File uploader */
    .stFileUploader > div > div > div {
        background-color: var(--rts-light-grey);
        border: 2px dashed var(--rts-grey);
        border-radius: 12px;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background-color: var(--rts-red);
    }
    
    /* Success/info boxes */
    .success-box {
        padding: 1rem;
        border-radius: 8px;
        background-color: rgba(118, 33, 35, 0.1);
        border: 2px solid var(--rts-red);
        color: var(--rts-dark-red);
        margin: 1rem 0;
    }
    
    /* Dataframes */
    .stDataFrame {
        border: 2px solid var(--rts-light-grey);
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Chat messages styling */
    .stChatMessage {
        background-color: var(--rts-light-grey);
        border-radius: 12px;
        margin: 0.5rem 0;
    }
    
    /* Toggle/checkbox styling */
    .stCheckbox > label {
        color: var(--rts-dark-red);
        font-weight: 500;
    }
    
    /* Divider styling */
    .stDivider {
        border-color: var(--rts-grey);
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: var(--rts-light-grey);
        border-radius: 8px;
        color: var(--rts-dark-red);
        font-weight: 600;
    }
    
    /* Metric containers */
    .metric-container {
        background-color: var(--rts-light-grey);
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid var(--rts-grey);
    }
    
    /* Light mode (default) - ensure proper contrast */
    .stSidebar .stSelectbox label,
    .stSidebar .stMarkdown p,
    .stSidebar .stMarkdown div,
    .stSidebar h2,
    .stSidebar h3 {
        color: var(--rts-dark-red) !important;
    }
    
    /* Removed dark mode CSS to prevent conflicts */
</style>
""", unsafe_allow_html=True)


def cleanup_temp_files():
    """
    Clean up any leftover temporary audio files
    """
    import glob
    temp_patterns = [
        "/tmp/*_converted.wav",
        "/tmp/tmp*.m4a", 
        "/tmp/tmp*.wav",
        "/var/folders/*/*/tmp*_converted.wav"
    ]
    
    cleaned = 0
    for pattern in temp_patterns:
        for file_path in glob.glob(pattern):
            try:
                os.unlink(file_path)
                cleaned += 1
            except:
                pass  # File might be in use
    
    return cleaned


def transcribe_audio_safely(model, audio_path):
    """
    Try different transcription methods for maximum compatibility
    """
    # Method 1: Standard transcription
    try:
        result = model.transcribe(audio_path, 
                                fp16=False,
                                verbose=False,
                                temperature=0)
        return result
    except Exception as e1:
        # Method 2: With different settings
        try:
            result = model.transcribe(audio_path,
                                    fp16=False,
                                    verbose=False,
                                    task="transcribe",
                                    language=None)
            return result
        except Exception as e2:
            # Method 3: Minimal settings
            try:
                result = model.transcribe(audio_path)
                return result
            except Exception as e3:
                raise Exception(f"All transcription methods failed. Method 1: {str(e1)}. Method 2: {str(e2)}. Method 3: {str(e3)}")


def convert_audio_with_ffmpeg(input_path):
    """
    Convert audio to WAV format using FFmpeg for better Whisper compatibility
    """
    try:
        output_path = input_path.replace(Path(input_path).suffix, "_converted.wav")
        
        # More aggressive FFmpeg conversion for problematic files
        cmd = [
            "ffmpeg", "-i", input_path,
            "-ac", "1",  # Convert to mono
            "-ar", "16000",  # Sample rate 16kHz (Whisper optimal)
            "-acodec", "pcm_s16le",  # Force specific codec
            "-f", "wav",  # Force WAV format
            "-y",  # Overwrite output
            output_path
        ]
        
        # Run FFmpeg conversion
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"FFmpeg conversion successful. Original: {input_path}, Converted: {output_path}")
            return output_path
        else:
            raise Exception(f"FFmpeg conversion failed: {result.stderr}")
            
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg for audio conversion.")
    except Exception as e:
        raise Exception(f"Audio conversion failed: {str(e)}")


# Initialize session state
if 'transcription' not in st.session_state:
    st.session_state.transcription = ""
if 'post_processed' not in st.session_state:
    st.session_state.post_processed = ""
if 'post_process_source' not in st.session_state:
    st.session_state.post_process_source = ""
if 'translation' not in st.session_state:
    st.session_state.translation = ""
if 'translate_source' not in st.session_state:
    st.session_state.translate_source = ""
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'chat_context' not in st.session_state:
    st.session_state.chat_context = ""
if 'chat_source_file' not in st.session_state:
    st.session_state.chat_source_file = ""

# Helper functions
def get_transcription_files():
    """Get list of transcription files from various directories"""
    files = []
    
    # Check transcriptions directory for both .json (old Flask) and .txt (new Streamlit)
    transcriptions_dir = Path("transcriptions")
    if transcriptions_dir.exists():
        for file in transcriptions_dir.glob("*.json"):
            files.append(("transcriptions", file))
        for file in transcriptions_dir.glob("*.txt"):
            files.append(("transcriptions", file))
    
    # Check post-processed directory for .txt files
    post_processed_dir = Path("post-processed")
    if post_processed_dir.exists():
        for file in post_processed_dir.glob("*.txt"):
            files.append(("post-processed", file))
    
    # Check current directory for .txt files (from desktop app)
    current_dir = Path(".")
    for file in current_dir.glob("*.txt"):
        files.append(("current", file))
    
    # Check uploads directory for .txt files
    uploads_dir = Path("uploads")
    if uploads_dir.exists():
        for file in uploads_dir.glob("*.txt"):
            files.append(("uploads", file))
    
    return files

def load_transcription_file(file_type, file_path):
    """Load transcription from file"""
    try:
        if file_type == "transcriptions" and file_path.suffix == ".json":
            # Load JSON format (from old Flask app)
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('text', '')
        else:
            # Load plain text format (from Streamlit app, desktop app, post-processed, etc.)
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return ""

def save_transcription_file(text, filename):
    """Save transcription to file"""
    try:
        # Ensure transcriptions directory exists
        transcriptions_dir = Path("transcriptions")
        transcriptions_dir.mkdir(exist_ok=True)
        
        # Save as .txt file
        file_path = transcriptions_dir / f"{filename}.txt"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        return str(file_path)
    except Exception as e:
        st.error(f"Error saving file: {str(e)}")
        return None


def save_post_processed_file(text, filename):
    """Save post-processed text to dedicated directory"""
    try:
        # Ensure post-processed directory exists
        post_processed_dir = Path("post-processed")
        post_processed_dir.mkdir(exist_ok=True)
        
        # Save as .txt file
        file_path = post_processed_dir / f"{filename}.txt"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        return str(file_path)
    except Exception as e:
        st.error(f"Error saving post-processed file: {str(e)}")
        return None

def save_translation_file(text, filename, language):
    """Save translation to file"""
    try:
        # Ensure translations directory exists
        translations_dir = Path("translations")
        translations_dir.mkdir(exist_ok=True)
        
        # Save as .txt file with language suffix
        file_path = translations_dir / f"{filename}_{language.lower()}.txt"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        return str(file_path)
    except Exception as e:
        st.error(f"Error saving file: {str(e)}")
        return None

def get_relevant_context(full_text, user_question, max_chars=6000):
    """Extract relevant context from full text based on user question"""
    # Simple keyword-based relevance (could be enhanced with embeddings)
    import re
    
    # Split text into paragraphs/sections
    paragraphs = full_text.split('\n\n')
    if not paragraphs:
        paragraphs = [full_text[i:i+1000] for i in range(0, len(full_text), 1000)]
    
    # Extract keywords from user question
    question_words = set(re.findall(r'\b\w+\b', user_question.lower()))
    question_words.discard('the')
    question_words.discard('and')
    question_words.discard('or')
    question_words.discard('but')
    question_words.discard('in')
    question_words.discard('on')
    question_words.discard('at')
    question_words.discard('to')
    question_words.discard('for')
    question_words.discard('of')
    question_words.discard('with')
    question_words.discard('by')
    
    # Score paragraphs by relevance
    scored_paragraphs = []
    for i, para in enumerate(paragraphs):
        if len(para.strip()) < 50:  # Skip very short paragraphs
            continue
        
        para_words = set(re.findall(r'\b\w+\b', para.lower()))
        # Count keyword matches
        matches = len(question_words.intersection(para_words))
        # Add position bonus (earlier paragraphs get slight boost)
        position_score = max(0, (len(paragraphs) - i) / len(paragraphs) * 0.2)
        total_score = matches + position_score
        
        if total_score > 0:
            scored_paragraphs.append((total_score, para))
    
    # Sort by relevance and combine until we hit character limit
    scored_paragraphs.sort(key=lambda x: x[0], reverse=True)
    
    context_parts = []
    total_chars = 0
    
    for score, para in scored_paragraphs:
        if total_chars + len(para) > max_chars:
            break
        context_parts.append(para)
        total_chars += len(para)
        if len(context_parts) >= 10:  # Limit number of sections
            break
    
    # If no relevant context found, use beginning of text
    if not context_parts:
        context_parts = [full_text[:max_chars]]
    
    return '\n\n'.join(context_parts)

# Header
st.markdown("""
<div class="main-header">
    <h1>🎓 RTS Lecture Translation</h1>
    <p>AI-powered transcription, translation, and lecture chatbot</p>
</div>
""", unsafe_allow_html=True)

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Whisper model selection
    whisper_model = st.selectbox(
        "Whisper Model",
        options=["tiny", "base", "small", "medium", "large-v3"],
        index=2,  # Default to 'small' (good balance of speed/quality)
        help="Larger models are more accurate but slower"
    )
    
    # Ollama model selection
    try:
        # Get available Ollama models
        ollama_models = []
        try:
            result = ollama.list()
            ollama_models = [model['name'] for model in result['models']]
        except:
            ollama_models = ["llama3.1:8b", "llama3.2"]
        
        ollama_model = st.selectbox(
            "Ollama Model",
            options=ollama_models,
            index=0 if ollama_models else 0,
            help="Local AI model for translation and chat"
        )
    except Exception as e:
        st.error(f"Error loading Ollama models: {str(e)}")
        ollama_model = "llama3.1:8b"
    
    st.divider()
    
    # Model info
    st.subheader("📊 Model Info")
    model_sizes = {
        "tiny": "39 MB",
        "base": "74 MB", 
        "small": "244 MB",
        "medium": "769 MB",
        "large-v3": "1550 MB"
    }
    st.write(f"**Whisper {whisper_model}**: {model_sizes.get(whisper_model, 'Unknown')}")
    st.write(f"**Ollama**: {ollama_model}")
    
    st.divider()
    
    # Cleanup section
    st.subheader("🧹 Cleanup")
    if st.button("Clean Temp Files", help="Remove leftover temporary audio files"):
        cleaned = cleanup_temp_files()
        if cleaned > 0:
            st.success(f"✅ Cleaned {cleaned} temporary files")
        else:
            st.info("No temporary files found")

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs(["🗣️ Transcribe", "📝 Post-Process", "🌍 Translate", "💬 Chat"])

with tab1:
    st.header("Audio Transcription")
    
    # Load existing transcription section
    st.subheader("📂 Load Existing Transcription")
    
    transcription_files = get_transcription_files()
    if transcription_files:
        file_options = [f"{file_type}: {file_path.name}" for file_type, file_path in transcription_files]
        selected_file_idx = st.selectbox(
            "Select a transcription file to load",
            options=range(len(file_options)),
            format_func=lambda x: file_options[x],
            index=None,
            placeholder="Choose a file..."
        )
        
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("📥 Load File", disabled=selected_file_idx is None, key="transcribe_load_file"):
                if selected_file_idx is not None:
                    file_type, file_path = transcription_files[selected_file_idx]
                    loaded_text = load_transcription_file(file_type, file_path)
                    if loaded_text:
                        st.session_state.transcription = loaded_text
                        st.success(f"✅ Loaded: {file_path.name}")
                        st.rerun()
        
        with col2:
            if selected_file_idx is not None:
                file_type, file_path = transcription_files[selected_file_idx]
                st.write(f"**File**: {file_path.name}")
                st.write(f"**Location**: {file_type}")
                if file_path.exists():
                    st.write(f"**Size**: {file_path.stat().st_size:,} bytes")
    else:
        st.info("No existing transcription files found.")
    
    st.divider()
    
    # Audio upload and transcription section
    st.subheader("🎵 Upload & Transcribe Audio")
    
    # Single vs Batch mode toggle
    batch_mode = st.toggle("📁 Batch Processing Mode", help="Upload multiple files for batch transcription")
    
    if batch_mode:
        uploaded_files = st.file_uploader(
            "Upload multiple audio files",
            type=['wav', 'mp3', 'mp4', 'm4a', 'flac', 'aac', 'ogg'],
            accept_multiple_files=True,
            help="Select multiple audio files to transcribe in batch"
        )
        uploaded_file = None  # Clear single file when in batch mode
    else:
        uploaded_file = st.file_uploader(
            "Upload an audio file",
            type=['wav', 'mp3', 'mp4', 'm4a', 'flac', 'aac', 'ogg'],
            help="Select an audio file to transcribe using OpenAI Whisper"
        )
        uploaded_files = None  # Clear batch files when in single mode
    
    # Single file processing
    if uploaded_file is not None:
        # Display file info
        st.write(f"**File**: {uploaded_file.name}")
        st.write(f"**Size**: {uploaded_file.size:,} bytes")
        
        # Audio player (safe file access)
        uploaded_file.seek(0)  # Reset to beginning for audio player
        st.audio(uploaded_file, format=f'audio/{uploaded_file.name.split(".")[-1]}')
        
        if st.button("🎯 Transcribe Audio", type="primary"):
            with st.spinner(f"Transcribing with Whisper {whisper_model}..."):
                try:
                    # Reset file pointer to beginning and read all content
                    uploaded_file.seek(0)
                    file_bytes = uploaded_file.read()
                    
                    # Save to temporary location with proper file handling
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(file_bytes)
                        tmp_file.flush()  # Ensure data is written to disk
                        tmp_path = tmp_file.name
                    
                    # Load Whisper model and transcribe
                    @st.cache_resource
                    def load_whisper_model(model_name):
                        return whisper.load_model(model_name)
                    
                    model = load_whisper_model(whisper_model)
                    
                    # Try different approaches to handle tensor errors
                    result = None
                    
                    # Method 1: Try direct transcription first
                    try:
                        st.info("Attempting direct transcription...")
                        result = model.transcribe(tmp_path, fp16=False, verbose=False)
                    except Exception as e1:
                        st.warning(f"Direct transcription failed: {str(e1)}")
                        
                        # Method 2: Try with FFmpeg conversion
                        try:
                            st.info("Converting audio format and retrying...")
                            converted_path = convert_audio_with_ffmpeg(tmp_path)
                            
                            # Try with converted file and different settings
                            result = model.transcribe(converted_path, 
                                                    fp16=False,
                                                    verbose=False,
                                                    temperature=0.0,
                                                    compression_ratio_threshold=2.4,
                                                    logprob_threshold=-1.0)
                            
                            # Clean up converted file
                            if os.path.exists(converted_path):
                                os.unlink(converted_path)
                                
                        except Exception as e2:
                            # Clean up on error
                            if 'converted_path' in locals() and os.path.exists(converted_path):
                                os.unlink(converted_path)
                            
                            # Method 3: Try with base model as last resort
                            if whisper_model == "large-v3":
                                st.warning("Trying with base model as fallback...")
                                try:
                                    base_model = whisper.load_model("base")
                                    result = base_model.transcribe(tmp_path, fp16=False)
                                except Exception as e3:
                                    raise Exception(f"All transcription methods failed. Method 1: {str(e1)}. Method 2: {str(e2)}. Method 3: {str(e3)}")
                            else:
                                raise Exception(f"Transcription failed with both direct and converted audio. Error 1: {str(e1)}. Error 2: {str(e2)}")
                    
                    if result is None:
                        raise Exception("Transcription returned no result")
                    
                    # Store transcription
                    st.session_state.transcription = result["text"]
                    
                    # Clean up temp file
                    os.unlink(tmp_path)
                    
                    st.success("✅ Transcription completed!")
                    
                except Exception as e:
                    st.error(f"❌ Transcription failed: {str(e)}")
    
    # Batch file processing
    elif uploaded_files is not None and len(uploaded_files) > 0:
        st.write(f"**Selected Files**: {len(uploaded_files)} files")
        
        # Show file list
        with st.expander("📋 File List", expanded=False):
            for i, file in enumerate(uploaded_files, 1):
                st.write(f"{i}. {file.name} ({file.size:,} bytes)")
        
        # Auto-save options
        col1, col2 = st.columns(2)
        with col1:
            auto_save = st.checkbox("💾 Auto-save transcriptions", value=True, 
                                  help="Automatically save each transcription to file")
        with col2:
            save_prefix = st.text_input("File prefix", value="batch_", 
                                      help="Prefix for saved filenames") if auto_save else ""
        
        if st.button(f"🎯 Transcribe All Files ({len(uploaded_files)})", type="primary"):
            # Initialize progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            results_container = st.container()
            
            # Load model once for batch processing
            with st.spinner(f"Loading Whisper {whisper_model} model..."):
                @st.cache_resource
                def load_whisper_model(model_name):
                    return whisper.load_model(model_name)
                
                model = load_whisper_model(whisper_model)
            
            successful_transcriptions = []
            failed_transcriptions = []
            
            # Process each file
            for i, file in enumerate(uploaded_files):
                try:
                    # Update status and force refresh
                    status_text.text(f"🎵 Processing {file.name} ({i+1}/{len(uploaded_files)})...")
                    progress_bar.progress(i / len(uploaded_files))
                    time.sleep(0.1)  # Small delay to ensure UI updates
                    
                    # Save to temporary location
                    # Reset file pointer to beginning and read content
                    file.seek(0)  # Ensure we're at the start of the file
                    file_content = file.read()
                    
                    if not file_content:
                        raise Exception("File appears to be empty or unreadable")
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(file_content)
                        tmp_path = tmp_file.name
                    
                    # Transcribe with progress indicator
                    status_text.text(f"🔄 Transcribing {file.name} ({i+1}/{len(uploaded_files)})...")
                    
                    try:
                        # Check file size and format
                        file_size = os.path.getsize(tmp_path) / (1024 * 1024)  # MB
                        status_text.text(f"🔄 Transcribing {file.name} ({file_size:.1f}MB) ({i+1}/{len(uploaded_files)})...")
                        
                        # Try direct transcription first
                        try:
                            result = transcribe_audio_safely(model, tmp_path)
                            transcription = result["text"]
                        except Exception as direct_error:
                            # If direct transcription fails, try with FFmpeg conversion
                            st.warning(f"Direct transcription failed for {file.name}, trying format conversion...")
                            
                            converted_path = convert_audio_with_ffmpeg(tmp_path)
                            try:
                                result = transcribe_audio_safely(model, converted_path)
                                transcription = result["text"]
                            finally:
                                # Clean up converted file
                                if os.path.exists(converted_path):
                                    os.unlink(converted_path)
                        
                        if not transcription or transcription.strip() == "":
                            raise Exception("Transcription resulted in empty text")
                    
                    except Exception as transcription_error:
                        # All transcription methods failed
                        raise Exception(f"Transcription failed: {str(transcription_error)}")
                    
                    # Auto-save if enabled
                    if auto_save:
                        status_text.text(f"💾 Saving {file.name} ({i+1}/{len(uploaded_files)})...")
                        filename = f"{save_prefix}{Path(file.name).stem}" if save_prefix else Path(file.name).stem
                        saved_path = save_transcription_file(transcription, filename)
                        if saved_path:
                            successful_transcriptions.append((file.name, saved_path, len(transcription)))
                        else:
                            failed_transcriptions.append((file.name, "Save failed"))
                    else:
                        successful_transcriptions.append((file.name, "Not saved", len(transcription)))
                    
                    # Clean up temp file
                    os.unlink(tmp_path)
                    
                    # Update progress with completion
                    progress_bar.progress((i + 1) / len(uploaded_files))
                    status_text.text(f"✅ Completed {file.name} ({i+1}/{len(uploaded_files)})")
                    time.sleep(0.5)  # Brief pause to show completion
                    
                except Exception as e:
                    error_details = str(e)
                    failed_transcriptions.append((file.name, error_details))
                    
                    # Clean up temp files
                    if 'tmp_path' in locals() and os.path.exists(tmp_path):
                        os.unlink(tmp_path)
                    
                    # Show error in status with longer pause
                    error_msg = f"❌ SKIPPING: {file.name} - {error_details}"
                    status_text.error(error_msg)
                    st.error(f"⚠️ Skipped {file.name}: {error_details}")
                    
                    # Update progress and continue to next file
                    progress_bar.progress((i + 1) / len(uploaded_files))
                    time.sleep(2)  # Pause to read error
                    
                    # Continue with next file instead of stopping batch
                    continue
            
            # Show results
            status_text.text("✅ Batch processing completed!")
            
            with results_container:
                st.subheader("📊 Batch Results")
                
                if successful_transcriptions:
                    st.success(f"✅ Successfully transcribed {len(successful_transcriptions)} files")
                    
                    # Results table
                    import pandas as pd
                    df = pd.DataFrame(successful_transcriptions, 
                                    columns=['Filename', 'Saved To', 'Length (chars)'])
                    st.dataframe(df, use_container_width=True)
                
                if failed_transcriptions:
                    st.error(f"❌ Failed to transcribe {len(failed_transcriptions)} files")
                    for filename, error in failed_transcriptions:
                        st.write(f"- **{filename}**: {error}")
            
            # Update session state with last transcription (for single view compatibility)
            if successful_transcriptions:
                # Load the last successful transcription for display
                last_file = successful_transcriptions[-1][1]  # saved path
                if last_file != "Not saved" and os.path.exists(last_file):
                    with open(last_file, 'r', encoding='utf-8') as f:
                        st.session_state.transcription = f.read()
    
    # Display transcription
    if st.session_state.transcription:
        st.subheader("📝 Transcription")
        transcription_text = st.text_area(
            "Transcribed Text",
            value=st.session_state.transcription,
            height=300,
            help="You can edit the transcription if needed"
        )
        
        # Update session state if edited
        if transcription_text != st.session_state.transcription:
            st.session_state.transcription = transcription_text
        
        # Save and download buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            save_filename = st.text_input(
                "Save as filename",
                value=uploaded_file.name.rsplit('.', 1)[0] if uploaded_file else "transcription",
                help="Enter filename (without extension)"
            )
        
        with col2:
            if st.button("💾 Save to File", key="transcribe_save_file"):
                if save_filename:
                    saved_path = save_transcription_file(st.session_state.transcription, save_filename)
                    if saved_path:
                        st.success(f"✅ Saved: {saved_path}")
                else:
                    st.error("Please enter a filename")
        
        with col3:
            st.download_button(
                label="⬇️ Download",
                data=st.session_state.transcription or "",
                file_name=f"{save_filename if save_filename else 'transcription'}.txt",
                mime="text/plain"
            )

with tab2:
    st.header("Post-Process Transcription")
    
    # Load text section
    st.subheader("📂 Load Text for Post-Processing")
    
    # Option 1: Load from current transcription
    if st.session_state.transcription:
        if st.button("📥 Use Current Transcription", help="Use the transcription from the Transcribe tab", key="postprocess_use_current"):
            st.session_state.post_process_source = st.session_state.transcription
            st.session_state.post_processed = ""  # Clear previous result
            st.success("✅ Loaded transcription for post-processing")
    else:
        st.info("💡 Transcribe an audio file first, or upload/browse files below")
    
    st.divider()
    
    # Option 2: Upload ANY text file  
    uploaded_text_file = st.file_uploader(
        "📤 Upload Any Text File",
        type=['txt', 'md', 'rtf'],
        help="Upload any text file to post-process (transcriptions, notes, etc.)",
        key="postprocess_file_upload"
    )
    
    if uploaded_text_file is not None:
        if st.button("📥 Load Uploaded File", key="postprocess_load_uploaded"):
            try:
                # Reset file pointer and read content
                uploaded_text_file.seek(0)
                file_content = uploaded_text_file.read().decode('utf-8')
                
                st.session_state.post_process_source = file_content
                st.session_state.post_processed = ""  # Clear previous result
                st.success(f"✅ Loaded: {uploaded_text_file.name}")
                
            except UnicodeDecodeError:
                # Try with different encoding
                try:
                    uploaded_text_file.seek(0)
                    file_content = uploaded_text_file.read().decode('latin-1')
                    st.session_state.post_process_source = file_content
                    st.session_state.post_processed = ""
                    st.success(f"✅ Loaded: {uploaded_text_file.name}")
                except Exception as e:
                    st.error(f"❌ Failed to decode file: {str(e)}")
            except Exception as e:
                st.error(f"❌ Failed to load file: {str(e)}")
    
    # Option 3: Browse existing transcription files
    with st.expander("📁 Browse Existing Transcription Files"):
        transcription_files = get_transcription_files()
        if transcription_files:
            file_options = [f"{file_type}: {file_path.name}" for file_type, file_path in transcription_files]
            selected_file_idx = st.selectbox(
                "Select a saved transcription",
                options=range(len(file_options)),
                format_func=lambda x: file_options[x],
                index=None,
                placeholder="Choose a file...",
                key="postprocess_browse_select"
            )
            
            if st.button("📥 Load Selected File", disabled=selected_file_idx is None, key="postprocess_load_selected"):
                if selected_file_idx is not None:
                    file_type, file_path = transcription_files[selected_file_idx]
                    loaded_text = load_transcription_file(file_type, file_path)
                    if loaded_text:
                        st.session_state.post_process_source = loaded_text
                        st.session_state.post_processed = ""  # Clear previous result
                        st.success(f"✅ Loaded: {file_path.name}")
        else:
            st.info("No saved transcription files found")
    
    st.divider()
    
    # Post-processing section
    if st.session_state.post_process_source:
        st.subheader("🔧 Post-Process Text")
        
        # Show source info
        char_count = len(st.session_state.post_process_source)
        st.info(f"📊 Source text: {char_count:,} characters")
        
        # File name input for context
        filename_hint = st.text_input(
            "📋 Filename/Topic Hint", 
            placeholder="e.g., Genesis 1 and the Meaning of Yom",
            help="Provide context about the lecture content to help with corrections"
        )
        
        if st.button("🔧 Post-Process Text", type="primary"):
            if not filename_hint.strip():
                st.warning("Please provide a filename or topic hint for context")
            else:
                with st.spinner("Post-processing transcription..."):
                    try:
                        # Split text into larger chunks to avoid over-processing
                        def split_into_chunks(text, max_chars=2000):
                            """Split text into chunks at sentence boundaries"""
                            chunks = []
                            current_chunk = ""
                            
                            # Split by sentences first
                            sentences = text.replace('!', '.').replace('?', '.').split('.')
                            
                            for sentence in sentences:
                                sentence = sentence.strip()
                                if not sentence:
                                    continue
                                    
                                # If adding this sentence would exceed limit, save current chunk
                                if len(current_chunk) + len(sentence) > max_chars and current_chunk:
                                    chunks.append(current_chunk.strip())
                                    current_chunk = sentence + ". "
                                else:
                                    current_chunk += sentence + ". "
                            
                            # Add the last chunk if it has content
                            if current_chunk.strip():
                                chunks.append(current_chunk.strip())
                                
                            return chunks
                        
                        # Create the base prompt template
                        def create_chunk_prompt(chunk_text):
                            return f"""Fix only obvious spelling errors in this text. Copy everything else word-for-word:

{chunk_text}"""
                        
                        # Split the text into chunks
                        text_chunks = split_into_chunks(st.session_state.post_process_source)
                        processed_chunks = []
                        
                        # Create progress tracking
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        # Process each chunk
                        for i, chunk in enumerate(text_chunks):
                            status_text.text(f"Processing chunk {i+1}/{len(text_chunks)}...")
                            progress_bar.progress((i + 1) / len(text_chunks))
                            
                            chunk_prompt = create_chunk_prompt(chunk)
                            response = ollama.generate(
                                model=ollama_model,
                                prompt=chunk_prompt
                            )
                            
                            processed_chunks.append(response['response'].strip())
                        
                        # Combine all processed chunks
                        st.session_state.post_processed = " ".join(processed_chunks)
                        
                        # Clear progress indicators
                        progress_bar.empty()
                        status_text.empty()
                        
                        st.success(f"✅ Post-processing completed! Processed {len(text_chunks)} chunks.")
                        
                    except Exception as e:
                        st.error(f"❌ Post-processing failed: {str(e)}")
    
    # Display and edit results
    if st.session_state.post_processed:
        st.subheader("📝 Post-Processed Result")
        
        # Show before/after stats
        original_chars = len(st.session_state.post_process_source)
        processed_chars = len(st.session_state.post_processed)
        st.info(f"📊 Original: {original_chars:,} chars → Processed: {processed_chars:,} chars")
        
        # Editable text area
        edited_text = st.text_area(
            "Edit the post-processed text if needed:",
            value=st.session_state.post_processed,
            height=400,
            help="Make any final edits to the post-processed transcription"
        )
        
        # Update session state if edited
        if edited_text != st.session_state.post_processed:
            st.session_state.post_processed = edited_text
        
        # Save functionality
        col1, col2 = st.columns([2, 1])
        with col1:
            save_filename = st.text_input(
                "💾 Save as:",
                value="post_processed_transcription",
                help="Filename for saving the post-processed text"
            )
        
        with col2:
            if st.button("💾 Save Post-Processed", type="secondary", key="postprocess_save_file"):
                if save_filename.strip():
                    saved_path = save_post_processed_file(st.session_state.post_processed, save_filename.strip())
                    if saved_path:
                        st.success(f"✅ Saved: {saved_path}")
                    else:
                        st.error("❌ Failed to save file")
                else:
                    st.warning("Please enter a filename")
    
    else:
        st.info("💡 Load text above and click 'Post-Process Text' to get started")

with tab3:
    st.header("Translation")
    
    # Load existing text section
    st.subheader("📂 Load Text to Translate")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**From Transcription Tab:**")
        if st.session_state.transcription:
            if st.button("📥 Load from Transcription", key="translate_load_from_transcription"):
                st.session_state.translate_source = st.session_state.transcription
                st.success("✅ Loaded from transcription tab")
                st.rerun()
            st.write(f"Preview: {st.session_state.transcription[:100]}...")
        else:
            st.info("No transcription available")
    
    with col2:
        st.write("**From File:**")
        transcription_files = get_transcription_files()
        if transcription_files:
            file_options = [f"{file_type}: {file_path.name}" for file_type, file_path in transcription_files]
            selected_translate_file = st.selectbox(
                "Select file to translate",
                options=range(len(file_options)),
                format_func=lambda x: file_options[x],
                index=None,
                placeholder="Choose a file...",
                key="translate_file_select"
            )
            
            if st.button("📥 Load Selected File", disabled=selected_translate_file is None, key="translate_load_selected_file"):
                if selected_translate_file is not None:
                    file_type, file_path = transcription_files[selected_translate_file]
                    loaded_text = load_transcription_file(file_type, file_path)
                    if loaded_text:
                        st.session_state.translate_source = loaded_text
                        st.success(f"✅ Loaded: {file_path.name}")
                        st.rerun()
        else:
            st.info("No files available")
    
    st.divider()
    
    # Translation source text
    source_text = st.text_area(
        "Text to Translate",
        value=st.session_state.translate_source,
        height=200,
        help="Enter or edit the text you want to translate"
    )
    
    # Update session state if edited
    if source_text != st.session_state.translate_source:
        st.session_state.translate_source = source_text
    
    # Translation settings
    col1, col2 = st.columns(2)
    
    with col1:
        target_language = st.selectbox(
            "Target Language",
            options=["Spanish", "Portuguese", "French", "German", "Italian", "Chinese", "Korean"],
            index=0
        )
    
    with col2:
        translation_style = st.selectbox(
            "Translation Style",
            options=["Theological/Academic", "General", "Conversational"],
            index=0
        )
    
    if st.button("🌍 Translate Text", type="primary", disabled=not source_text, key="translate_button"):
        with st.spinner(f"Translating to {target_language}..."):
            try:
                # Clear any potential session contamination
                temp_chat = None
                if 'chat_context' in st.session_state:
                    temp_chat = st.session_state.chat_context
                    st.session_state.chat_context = ""
                
                # Create translation prompt template
                style_instructions = {
                    "Theological/Academic": "Maintain theological terminology accuracy and academic tone. Preserve technical terms and concepts.",
                    "General": "Use clear, accessible language while maintaining accuracy.",
                    "Conversational": "Use natural, conversational language that's easy to understand."
                }
                
                def create_translation_prompt(text_to_translate):
                    return f"""You are a LITERAL translator. Your job is DIRECT, WORD-FOR-WORD translation ONLY.

STRICT RULES - FOLLOW EXACTLY:
1. TRANSLATE EVERY SINGLE WORD - Do not skip, summarize, or paraphrase anything
2. MAINTAIN EXACT STRUCTURE - Keep all paragraphs, sentences, and punctuation
3. NO INTERPRETATION - Do not explain, analyze, or add context
4. NO THIRD PERSON - Do not write "The professor said" or "The lecture discusses"
5. DIRECT TRANSLATION ONLY - If the original says "All right, lecture five", translate it as "Está bien, conferencia cinco"
6. PRESERVE SPEAKING STYLE - Keep informal language, hesitations, corrections
7. NO SUMMARIES - This is not a summary, it is a direct translation

FORBIDDEN:
- Adding "El profesor explicó..." (The professor explained...)
- Restructuring the content
- Writing about the lecture instead of translating it
- Summarizing any part

Translation style: {style_instructions[translation_style]}

TRANSLATE THIS EXACT TEXT TO {target_language}:
{text_to_translate}"""
                
                # Handle long content by chunking if necessary
                max_chars = 12000  # Safe limit for context window
                if len(source_text) > max_chars:
                    st.warning(f"⚠️ Text is very long ({len(source_text):,} characters). Processing in chunks for better quality.")
                    
                    # Split into chunks
                    chunks = [source_text[i:i+max_chars] for i in range(0, len(source_text), max_chars)]
                    translated_chunks = []
                    
                    progress_bar = st.progress(0)
                    for i, chunk in enumerate(chunks):
                        progress_bar.progress((i + 1) / len(chunks))
                        
                        prompt = create_translation_prompt(chunk)
                        response = ollama.chat(
                            model=ollama_model,
                            messages=[{'role': 'user', 'content': prompt}]
                        )
                        
                        translated_chunks.append(response['message']['content'])
                    
                    # Combine chunks
                    st.session_state.translation = '\n\n'.join(translated_chunks)
                    progress_bar.empty()
                    
                else:
                    # Single translation for shorter text
                    prompt = create_translation_prompt(source_text)
                    response = ollama.chat(
                        model=ollama_model,
                        messages=[{'role': 'user', 'content': prompt}]
                    )
                    
                    st.session_state.translation = response['message']['content']
                
                # Restore chat context if it was cleared
                if temp_chat is not None:
                    st.session_state.chat_context = temp_chat
                    
                st.success("✅ Translation completed!")
                
            except Exception as e:
                # Restore chat context even on error
                if temp_chat is not None:
                    st.session_state.chat_context = temp_chat
                st.error(f"❌ Translation failed: {str(e)}")
    
    # Display translation
    if st.session_state.translation:
        st.subheader(f"🌍 Translation ({target_language})")
        translated_text = st.text_area(
            "Translated Text",
            value=st.session_state.translation,
            height=300,
            help="You can edit the translation if needed"
        )
        
        # Update session state if edited
        if translated_text != st.session_state.translation:
            st.session_state.translation = translated_text
        
        # Save and download buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            translation_filename = st.text_input(
                "Save as filename",
                value="translation",
                help="Enter filename (without extension)",
                key="translation_filename"
            )
        
        with col2:
            if st.button("💾 Save Translation", key="translate_save_file"):
                if translation_filename:
                    saved_path = save_translation_file(st.session_state.translation, translation_filename, target_language)
                    if saved_path:
                        st.success(f"✅ Saved: {saved_path}")
                else:
                    st.error("Please enter a filename")
        
        with col3:
            st.download_button(
                label="⬇️ Download",
                data=st.session_state.translation or "",
                file_name=f"{translation_filename}_{target_language.lower()}.txt" if translation_filename else f"translation_{target_language.lower()}.txt",
                mime="text/plain"
            )

with tab4:
    st.header("Chat About Lecture")
    
    # Load lecture content section
    st.subheader("📚 Select Lecture Content for Chat")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**From Transcription Tab:**")
        if st.session_state.transcription:
            if st.button("💬 Chat About Current Transcription"):
                st.session_state.chat_context = st.session_state.transcription
                st.session_state.chat_source_file = "Current transcription"
                st.success("✅ Loaded current transcription for chat")
                st.rerun()
            st.write(f"Preview: {st.session_state.transcription[:150]}..." if len(st.session_state.transcription) > 150 else st.session_state.transcription[:150])
        else:
            st.info("No current transcription available")
    
    with col2:
        st.write("**From File:**")
        transcription_files = get_transcription_files()
        if transcription_files:
            file_options = [f"{file_type}: {file_path.name}" for file_type, file_path in transcription_files]
            selected_chat_file = st.selectbox(
                "Select lecture file to chat about",
                options=range(len(file_options)),
                format_func=lambda x: file_options[x],
                index=None,
                placeholder="Choose a lecture...",
                key="chat_file_select"
            )
            
            if st.button("💬 Load Selected File for Chat", disabled=selected_chat_file is None):
                if selected_chat_file is not None:
                    file_type, file_path = transcription_files[selected_chat_file]
                    loaded_text = load_transcription_file(file_type, file_path)
                    if loaded_text:
                        st.session_state.chat_context = loaded_text
                        st.session_state.chat_source_file = file_path.name
                        st.success(f"✅ Loaded: {file_path.name}")
                        st.rerun()
        else:
            st.info("No lecture files available")
    
    # Display current chat context info
    if st.session_state.chat_context:
        full_length = len(st.session_state.chat_context)
        word_count = len(st.session_state.chat_context.split())
        
        st.success(f"📖 **Active Lecture**: {st.session_state.chat_source_file}")
        st.info(f"📊 **Lecture Stats**: {full_length:,} characters • {word_count:,} words • ~{word_count//200:.0f} min read")
        
        with st.expander("📄 View Lecture Preview"):
            preview_text = st.session_state.chat_context[:1000] + "..." if len(st.session_state.chat_context) > 1000 else st.session_state.chat_context
            st.text(preview_text)
        
        with st.expander("🔍 How Smart Context Works"):
            st.markdown("""
            **The AI can handle your full lecture!** Here's how:
            
            1. **Full Lecture Storage**: Your entire lecture is loaded ({:,} characters)
            2. **Smart Context Extraction**: For each question, the AI extracts the most relevant 6,000 characters
            3. **Keyword Matching**: Finds sections that match your question's keywords
            4. **Relevance Scoring**: Prioritizes the most relevant paragraphs
            5. **Comprehensive Understanding**: The AI knows it's working with selected portions
            
            This means you can ask about **any part** of the lecture, and the AI will find and focus on the relevant sections!
            """.format(full_length))
    else:
        st.warning("⚠️ No lecture loaded. Please select a lecture above to start chatting.")
    
    st.divider()
    
    # Chat interface - only show if context is loaded
    if st.session_state.chat_context:
        st.subheader("💬 Chat Interface")
        
        # Display chat history
        for i, (role, message) in enumerate(st.session_state.chat_history):
            if role == "user":
                st.chat_message("user").write(message)
            else:
                st.chat_message("assistant").write(message)
        
        # Chat input
        user_input = st.chat_input("Ask a question about the lecture...")
        
        if user_input:
            # Add user message to history
            st.session_state.chat_history.append(("user", user_input))
            st.chat_message("user").write(user_input)
            
            # Generate AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        # Extract relevant context based on the question
                        relevant_context = get_relevant_context(
                            st.session_state.chat_context, 
                            user_input, 
                            max_chars=6000
                        )
                        
                        # Get lecture stats for user info
                        full_length = len(st.session_state.chat_context)
                        context_length = len(relevant_context)
                        
                        prompt = f"""You are an AI assistant specializing in theological education. You are helping a student understand lecture content.

LECTURE: {st.session_state.chat_source_file}
FULL LECTURE LENGTH: {full_length:,} characters
RELEVANT CONTEXT PROVIDED: {context_length:,} characters (selected based on your question)

RELEVANT LECTURE CONTEXT:
{relevant_context}

STUDENT QUESTION: {user_input}

INSTRUCTIONS:
- Provide helpful, accurate responses based on the relevant lecture content provided above
- Reference specific points from the lecture when relevant
- If the question relates to topics that might be elsewhere in the full lecture, acknowledge that this is a selected portion
- Maintain a scholarly but accessible tone appropriate for seminary students  
- Be specific about what parts of the lecture you're referencing

Please provide a thoughtful response:"""
                        
                        response = ollama.chat(
                            model=ollama_model,
                            messages=[{'role': 'user', 'content': prompt}]
                        )
                        
                        ai_response = response['message']['content']
                        st.write(ai_response)
                        
                        # Add AI response to history
                        st.session_state.chat_history.append(("assistant", ai_response))
                        
                    except Exception as e:
                        error_msg = f"Sorry, I encountered an error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.chat_history.append(("assistant", error_msg))
        
        # Chat management buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.session_state.chat_history:
                if st.button("🗑️ Clear Chat History"):
                    st.session_state.chat_history = []
                    st.rerun()
        
        with col2:
            if st.button("🔄 Change Lecture"):
                st.session_state.chat_context = ""
                st.session_state.chat_source_file = ""
                st.session_state.chat_history = []
                st.rerun()
        
        with col3:
            if st.session_state.chat_history:
                # Create chat export
                chat_export = f"Chat about: {st.session_state.chat_source_file}\n"
                chat_export += "="*50 + "\n\n"
                for role, message in st.session_state.chat_history:
                    chat_export += f"{'Student' if role == 'user' else 'AI Assistant'}: {message}\n\n"
                
                st.download_button(
                    label="💾 Export Chat",
                    data=chat_export,
                    file_name=f"chat_{st.session_state.chat_source_file.replace('.', '_')}.txt",
                    mime="text/plain"
                )
    
    else:
        st.info("👆 Please select a lecture above to start chatting about its content.")

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    🎓 RTS Lecture Translation | Powered by OpenAI Whisper & Ollama | Built with Streamlit
</div>
""", unsafe_allow_html=True)