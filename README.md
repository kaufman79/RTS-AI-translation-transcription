# RTS Lecture Translation

A local AI-powered prototype for transcribing and translating theological seminary lectures to Spanish with interactive chat functionality.

## Purpose

This application helps Reformed Theological Seminary (RTS) and other theological institutions make their lectures accessible to Spanish-speaking students and communities by providing:

- **Audio Transcription**: Convert lecture recordings to text using OpenAI Whisper
- **Translation**: Translate transcriptions to Spanish (or other languages) using local Ollama models
- **Interactive Chat**: Ask questions about lecture content with AI assistance
- **Local Processing**: Everything runs locally for privacy and data security

## Features

- Upload audio files (WAV, MP3, MP4, M4A, FLAC)
- Automatic transcription using OpenAI Whisper
- Translation to multiple languages with theological context awareness
- Chat interface to discuss lecture content
- Responsive web interface
- Local AI processing (no external API calls)

## Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai/) installed locally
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

4. Set up Ollama and pull required model:
   ```bash
   ollama pull llama3.2
   ```

5. Create environment file (optional):
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## Usage

1. Start the application:
   ```bash
   python app.py
   ```

2. Open your browser to `http://localhost:5000`

3. Upload an audio file of a lecture

4. Review the transcription and translate if needed

5. Use the chat feature to ask questions about the lecture content

## Configuration

The application can be configured via environment variables:

- `SECRET_KEY`: Flask session secret key
- `OLLAMA_MODEL`: Ollama model to use (default: llama3.2)
- `WHISPER_MODEL`: Whisper model size (default: base)

## Project Structure

```
RTS-lecture-translation/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── .env.example       # Environment variables template
├── .gitignore         # Git ignore rules
├── README.md          # This file
├── templates/         # HTML templates
│   └── index.html
├── static/            # CSS and JavaScript files
│   ├── style.css
│   └── script.js
├── uploads/           # Uploaded audio files storage
└── venv/              # Virtual environment (created after setup)
```

## Technical Notes

- **Privacy**: All processing happens locally - no data sent to external services
- **Performance**: First transcription may be slow as Whisper downloads models
- **Storage**: Uploaded files are stored in the `uploads/` directory
- **Models**: Uses Whisper "base" model for speed vs accuracy balance

## Development

This is a prototype for demonstration and testing purposes. For production use, consider:

- Adding user authentication
- Implementing file cleanup routines
- Adding more robust error handling
- Optimizing model selection based on hardware
- Adding support for more languages and models

## License

Educational/prototype use for theological institutions.