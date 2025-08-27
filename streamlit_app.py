"""
RTS Lecture Translation - Streamlit Web App
AI-powered transcription and translation for theological seminaries
"""

import streamlit as st
import whisper
import ollama
import os
import tempfile
from pathlib import Path
import json


# Page config
st.set_page_config(
    page_title="RTS Lecture Translation",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .stTextArea > div > div > textarea {
        font-family: 'Courier New', monospace;
    }
    .success-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'transcription' not in st.session_state:
    st.session_state.transcription = ""
if 'translation' not in st.session_state:
    st.session_state.translation = ""
if 'translate_source' not in st.session_state:
    st.session_state.translate_source = ""
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Helper functions
def get_transcription_files():
    """Get list of transcription files from various directories"""
    files = []
    
    # Check transcriptions directory (from Flask app)
    transcriptions_dir = Path("transcriptions")
    if transcriptions_dir.exists():
        for file in transcriptions_dir.glob("*.json"):
            files.append(("transcriptions", file))
    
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
            # Load JSON format (from Flask app)
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('text', '')
        else:
            # Load plain text format (from desktop app)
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
        index=4,  # Default to 'large-v3'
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

# Main content tabs
tab1, tab2, tab3 = st.tabs(["🎵 Transcribe", "🌍 Translate", "💬 Chat"])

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
            if st.button("📥 Load File", disabled=selected_file_idx is None):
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
        
        # Audio player
        st.audio(uploaded_file, format=f'audio/{uploaded_file.name.split(".")[-1]}')
        
        if st.button("🎯 Transcribe Audio", type="primary"):
            with st.spinner(f"Transcribing with Whisper {whisper_model}..."):
                try:
                    # Save uploaded file to temporary location
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(uploaded_file.read())
                        tmp_path = tmp_file.name
                    
                    # Load Whisper model and transcribe
                    @st.cache_resource
                    def load_whisper_model(model_name):
                        return whisper.load_model(model_name)
                    
                    model = load_whisper_model(whisper_model)
                    result = model.transcribe(tmp_path)
                    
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
                    status_text.text(f"Processing {file.name} ({i+1}/{len(uploaded_files)})...")
                    
                    # Save to temporary location
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(file.read())
                        tmp_path = tmp_file.name
                    
                    # Transcribe
                    result = model.transcribe(tmp_path)
                    transcription = result["text"]
                    
                    # Auto-save if enabled
                    if auto_save:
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
                    
                    # Update progress
                    progress_bar.progress((i + 1) / len(uploaded_files))
                    
                except Exception as e:
                    failed_transcriptions.append((file.name, str(e)))
                    if 'tmp_path' in locals():
                        os.unlink(tmp_path)  # Clean up even on error
            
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
            if st.button("💾 Save to File"):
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
    st.header("Translation")
    
    # Load existing text section
    st.subheader("📂 Load Text to Translate")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**From Transcription Tab:**")
        if st.session_state.transcription:
            if st.button("📥 Load from Transcription"):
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
            
            if st.button("📥 Load Selected File", disabled=selected_translate_file is None):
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
    
    if st.button("🌍 Translate Text", type="primary", disabled=not source_text):
        with st.spinner(f"Translating to {target_language}..."):
            try:
                # Create translation prompt
                style_instructions = {
                    "Theological/Academic": "Maintain theological terminology accuracy and academic tone. Preserve technical terms and concepts.",
                    "General": "Use clear, accessible language while maintaining accuracy.",
                    "Conversational": "Use natural, conversational language that's easy to understand."
                }
                
                prompt = f"""Translate the following text to {target_language}. 
                
Translation style: {style_instructions[translation_style]}

Text to translate:
{source_text}"""
                
                # Call Ollama
                response = ollama.chat(
                    model=ollama_model,
                    messages=[{'role': 'user', 'content': prompt}]
                )
                
                st.session_state.translation = response['message']['content']
                st.success("✅ Translation completed!")
                
            except Exception as e:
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
            if st.button("💾 Save Translation"):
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

with tab3:
    st.header("Chat About Lecture")
    
    if not st.session_state.transcription:
        st.info("📝 Please transcribe an audio file first to enable chat functionality.")
    else:
        # Chat interface
        st.subheader("💬 Ask questions about the lecture content")
        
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
                        prompt = f"""You are an AI assistant helping with theological lecture content.

Context from lecture transcription:
{st.session_state.transcription[:4000]}...

User question: {user_input}

Please provide a helpful response based on the lecture content. If the question isn't directly related to the lecture content, politely redirect to the lecture topic."""
                        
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
        
        # Clear chat button
        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.rerun()

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    🎓 RTS Lecture Translation | Powered by OpenAI Whisper & Ollama | Built with Streamlit
</div>
""", unsafe_allow_html=True)