# CLAUDE.md - AI Assistant Context

## Project Overview
This is the **RTS Lecture Translation** project - a comprehensive AI-powered web application for transcribing and translating theological seminary lectures using local AI models.

## Current Architecture

### **Single Streamlit Web App** (`streamlit_app.py`)
- Modern web interface with 3 tabs: Transcribe, Translate, Chat
- **Single & Batch processing** - handles both individual and multiple files
- Uses Whisper **large-v3** model (3GB, highest quality)
- Uses Ollama **Llama 3.1** for translation and chat
- Independent tab functionality with load/save capabilities
- File management across multiple directories
- **Batch mode**: Progress tracking, auto-save, results summary table

## Key Technical Details

### Models in Use
- **Whisper large-v3**: Default transcription model (cached in `~/.cache/whisper/`)
- **Llama 3.1**: Local translation and chat via Ollama
- **All processing local**: No external API calls

### File Structure
- `transcriptions/`: Saved transcription files
- `translations/`: Saved translation files  
- `audio_files/`: Sample theological lectures
- Models auto-detected and cached

### Dependencies  
- Streamlit (web framework)
- OpenAI Whisper (transcription)
- Ollama (local LLM)
- FFmpeg (audio processing)

## Recent Changes Made
1. **Replaced Flask app** with Streamlit (better UI, no session limits)
2. **Enhanced file management** - load/save transcriptions independently
3. **Independent tabs** - each can work standalone
4. **Updated to large-v3** model for best quality
5. **Added batch processing** - multiple file upload with progress tracking
6. **Removed desktop app** - all functionality now in web app
7. **Cleaned up** - removed desktop app files, updated docs

## Common Commands
```bash
# Start web app (only interface needed)
./run_streamlit.sh

# Check available models
ollama list
```

## Known Issues & Solutions
- **FFmpeg required**: Auto-installed via Homebrew in launchers
- **Large downloads**: Whisper models cached after first use
- **Session storage**: Fixed with file-based system (no 4KB cookie limit)

## User Workflow
### Single File:
1. **Transcribe**: Upload audio → large-v3 model → save to file
2. **Translate**: Load transcription → Llama 3.1 → theological context → save
3. **Chat**: Ask questions about lecture content with full context

### Batch Processing:
1. **Toggle batch mode** → Upload multiple files
2. **Set auto-save options** → Process all with progress tracking
3. **View results table** → Check successful/failed transcriptions
4. **Translate selectively** → Load any file for translation

This setup provides high-quality theological transcriptions with local privacy and efficient batch processing.