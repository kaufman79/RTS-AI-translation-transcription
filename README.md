# RTS Lecture Translation

A comprehensive AI-powered web application for transcribing and translating theological seminary lectures to Spanish and other languages, featuring batch processing and interactive chat functionality.

## Purpose

This application helps Reformed Theological Seminary (RTS) and other theological institutions make their lectures accessible to Spanish-speaking students and communities by providing:

- **Audio Transcription**: Convert lecture recordings to text using OpenAI Whisper (large-v3 model)
- **Batch Processing**: Transcribe multiple files simultaneously with progress tracking
- **Translation**: Translate transcriptions using local Ollama models (Llama 3.1)
- **Interactive Chat**: Ask questions about lecture content with AI assistance
- **Local Processing**: Everything runs locally for privacy and data security
- **File Management**: Load/save transcriptions and translations independently

## Features

### 🎓 **Streamlit Web App**
- **Modern tabbed interface** with intuitive navigation
- **Single & Batch transcription** - upload one file or multiple files
- **Progress tracking** with real-time status updates
- **Auto-save functionality** for batch processing
- **File management system** - load existing transcriptions from various sources
- **Model selection** - choose Whisper and Ollama models
- **Independent tabs** - each tab works standalone
- **Download capabilities** - save transcriptions and translations

### 🎵 **Transcription Features**
- Upload audio files (WAV, MP3, MP4, M4A, FLAC, AAC, OGG)
- **Batch mode**: Process multiple files with one click
- **Progress visualization**: See which file is processing
- **Results summary**: Table showing successful/failed transcriptions
- Load existing transcription files from multiple directories
- Edit transcriptions before saving

### 🌍 **Translation Features**  
- **Independent operation** - load text from files or transcription tab
- **Multiple languages**: Spanish, Portuguese, French, German, Italian, Chinese, Korean
- **Translation styles**: Theological/Academic, General, Conversational
- **Smart context prompts** for theological accuracy
- Save translations with language suffix

### 💬 **Chat Features**
- Interactive Q&A about lecture content
- Full conversation history
- Context-aware responses using transcription content
- Theological expertise with Llama 3.1

### 🤖 **AI Models**
- **Whisper large-v3**: Highest quality transcription (3GB model)
- **Llama 3.1**: Local translation and chat capabilities
- **Theological context**: Specialized prompts for academic accuracy
- **Model caching**: Fast performance after initial load

## Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai/) installed locally
- [FFmpeg](https://ffmpeg.org/) for audio processing
- At least 8GB RAM recommended for AI models

## Installation

1. Clone or download this project
2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install system dependencies:
   ```bash
   # macOS (with Homebrew)
   brew install ffmpeg ollama
   
   # Start Ollama and pull model
   ollama pull llama3.1
   ```

## Usage

### 🌐 **Web Interface**

1. Start the Streamlit app:
   ```bash
   ./run_streamlit.sh
   # OR
   streamlit run streamlit_app.py
   ```

2. Open your browser to `http://localhost:8501`

3. Use the three tabs:

#### **🎵 Transcribe Tab**
- **Load existing**: Browse and load transcription files from multiple directories
- **Single mode**: Upload one audio file, get transcription
- **Batch mode**: Toggle batch processing, upload multiple files
- **Auto-save**: Automatically save batch transcriptions with custom prefix
- **Progress tracking**: Real-time progress bar and status updates
- **Results table**: Summary of successful/failed transcriptions

#### **🌍 Translate Tab** 
- **Independent operation**: Load text from transcription tab OR from files
- **File browser**: Select any existing transcription file
- **Language selection**: Choose target language and translation style
- **Edit capability**: Modify translations before saving
- **Smart saving**: Files saved with language suffix

#### **💬 Chat Tab**
- **Context-aware**: Uses transcription content for relevant answers
- **Conversation history**: Full chat history maintained
- **Theological expertise**: Llama 3.1 with academic context

## Configuration

- **Streamlit Sidebar**: Select Whisper and Ollama models
- **Environment Variables**:
  - `TK_SILENCE_DEPRECATION=1`: Suppress macOS Tk warnings (auto-set)

## Project Structure

```
RTS-lecture-translation/
├── streamlit_app.py        # Main Streamlit web application
├── run_streamlit.sh        # App launcher script
├── requirements.txt        # Python dependencies
├── README.md              # This documentation
├── CLAUDE.md              # AI assistant context
├── audio_files/           # Sample audio lectures
├── transcriptions/        # Saved transcription files (.txt)
├── translations/          # Saved translation files (.txt)
└── venv/                  # Virtual environment
```

## Technical Notes

- **Privacy**: All processing happens locally - no data sent to external services
- **Performance**: First run downloads Whisper models (large-v3 ≈ 3GB)
- **Storage**: Files organized in dedicated transcriptions/ and translations/ folders
- **Batch Processing**: Efficient handling of multiple files with progress tracking
- **Error Handling**: Graceful recovery from individual file failures in batch mode
- **File Formats**: Supports all major audio formats via FFmpeg

## Model Information

### Whisper Models
- **tiny** (39MB): Fastest, basic quality
- **base** (74MB): Good speed/quality balance  
- **small** (244MB): Better accuracy
- **medium** (769MB): High accuracy
- **large-v3** (1550MB): **Default** - Best accuracy for theological content

### Ollama Models
- **Llama 3.1**: **Recommended** for translation and chat
- **Llama 3.2**: Alternative option
- Custom models supported via Ollama

## Workflow Examples

### 1. **Single File Processing**
1. Transcribe tab → Upload audio → Transcribe → Save
2. Translate tab → Load from transcription → Translate → Save
3. Chat tab → Ask questions about content

### 2. **Batch Processing**
1. Transcribe tab → Toggle batch mode → Upload multiple files
2. Enable auto-save → Set prefix → Transcribe all
3. View results table → Check successful/failed files
4. Translate tab → Load any transcription file → Translate

### 3. **Mixed Workflow**
- Load existing transcriptions from any source
- Process new files in batch
- Translate selectively based on content
- Chat about any loaded transcription

## Batch Processing Benefits

✅ **Efficiency**: Process 10+ files in one operation  
✅ **Progress Tracking**: Real-time status and progress bar  
✅ **Error Resilience**: Individual file failures don't stop the batch  
✅ **Auto-Save**: Automatic file naming and organization  
✅ **Results Summary**: Clear success/failure reporting  
✅ **Model Reuse**: Load Whisper model once for entire batch  

## Development Notes

- **Streamlit**: Modern web framework with excellent UI components
- **Session Management**: Proper state handling for complex workflows
- **File Management**: Smart detection across multiple directories
- **Batch Processing**: Efficient parallel-style processing with progress updates
- **Error Handling**: Graceful degradation and helpful error messages
- **Model Caching**: Whisper models cached for performance
- **Pandas Integration**: Results displayed in interactive tables

## License

Educational/prototype use for theological institutions.

---

*Powered by OpenAI Whisper, Ollama (Llama 3.1), and Streamlit*