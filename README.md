# QWEN-TTS Generator

A Streamlit web application for text-to-speech synthesis using the [Qwen-TTS API](https://github.com/JhonDoeMax/qwen-tts-docker).

## Features

- Text-to-speech generation via REST API
- Support for multiple speakers: Vivian, Serena, Uncle_Fu, Dylan, Eric, Ryan, Aiden, Ono_Anna, Sohee
- Streaming audio playback support
- Configurable TTS endpoint
- Multiple output formats: opus, wav, flac, ogg, mp3
- Adjustable parameters: temperature, top_k, top_p, repetition_penalty, etc.

## Requirements

- Python 3.12+
- streamlit
- requests

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

3. Open http://localhost:8501 in your browser

## Configuration

- **TTS Endpoint**: Configure the API endpoint (default: http://localhost:8188/tts/generate)
- **Speaker**: Enter speaker name (default: Vivian)
- **Language**: Select language or use Auto-detect
- **Output Format**: Choose audio format
- **Enable Streaming**: Enable real-time audio streaming

## Development

The project includes a devcontainer configuration for development in Docker.

### Devcontainer Setup

1. Open the project in VS Code
2. Install the "Dev Containers" extension
3. Click "Reopen in Container" when prompted

## API Endpoint

The TTS service should implement the following endpoint:

- **URL**: `/tts/generate`
- **Method**: POST
- **Content-Type**: application/json

### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| text | string | Yes | Text to synthesize |
| stream | boolean | No | Enable streaming |
| task_type | string | No | CustomVoice, VoiceDesign, or Base |
| language | string | No | Language code (e.g., english, chinese) |
| output_format | string | No | Audio format (opus, wav, flac, ogg, mp3) |
| speaker | string | No | Speaker name |

## License

MIT
