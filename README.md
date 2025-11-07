# YouTube Video Transcript Downloader and Summarizer

A comprehensive Python program for downloading YouTube video transcripts and generating summaries using various AI models including OpenAI GPT, Hugging Face transformers, and extractive summarization methods.

## Features

- **Transcript Download**: Download transcripts from YouTube videos in multiple languages
- **Multiple Summary Methods**:
  - OpenAI GPT-based summarization (requires API key)
  - Azure OpenAI (supports Azure OpenAI Service)
  - Hugging Face transformer models (local processing)
  - Extractive summarization (no external dependencies)
- **Flexible Output**: Save transcripts in TXT, JSON, or SRT format
- **Batch Processing**: Process multiple videos at once
- **CLI Interface**: Easy-to-use command-line interface
- **Configurable**: Customizable settings via config file
- **Multi-language Support**: Download transcripts in preferred languages
- **Comprehensive Logging**: Detailed logging for troubleshooting

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Optional: Set up API keys**
   - For OpenAI summarization, set the `OPENAI_API_KEY` environment variable
   - For Azure OpenAI, set `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT` environment variables
   - Or add your credentials to `config.json`
   - See `AZURE_OPENAI_SETUP.md` for detailed Azure OpenAI configuration

## Quick Start

### Basic Usage

Download a transcript and generate a simple summary:

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### With Azure OpenAI Summary

```bash
python main.py "VIDEO_ID" --summarizer azure-openai --summary-type brief
```

### With OpenAI Summary

```bash
python main.py "VIDEO_ID" --summarizer openai --summary-type brief
```

### Extractive Summary with Custom Length

```bash
python main.py "https://youtu.be/VIDEO_ID" --summarizer extractive --num-sentences 5
```

### Save in JSON Format

```bash
python main.py "VIDEO_ID" --format json --output-dir ./my_output
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `video_url` | YouTube video URL or video ID | Required |
| `--output-dir`, `-o` | Output directory for files | `./data_output` |
| `--format`, `-f` | Output format (txt, json, srt) | `txt` |
| `--languages`, `-l` | Preferred transcript languages | `en` |
| `--no-auto-generated` | Skip auto-generated transcripts | False |
| `--no-summary` | Skip summary generation | False |
| `--summarizer` | Summarization method (openai, azure-openai, extractive, huggingface) | `extractive` |
| `--summary-type` | Type of summary for OpenAI | `detailed` |
| `--max-summary-length` | Maximum length of summary | None |
| `--num-sentences` | Number of sentences for extractive summary | None |
| `--openai-model` | OpenAI/Azure model to use | `gpt-3.5-turbo` |
| `--azure-endpoint` | Azure OpenAI endpoint URL | None |
| `--azure-api-version` | Azure OpenAI API version | `2024-02-15-preview` |
| `--huggingface-model` | Hugging Face model to use | `facebook/bart-large-cnn` |
| `--config` | Configuration file path | `config.json` |
| `--verbose`, `-v` | Enable verbose output | False |

## Examples

### 1. Basic Transcript Download

```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

This will:
- Download the transcript in English
- Generate an extractive summary
- Save both to `./data_output/`

### 2. OpenAI Summary (Requires API Key)

```bash
# Set environment variable
export OPENAI_API_KEY="your-api-key-here"

# Generate brief summary
python main.py "VIDEO_ID" --summarizer openai --summary-type brief

# Generate bullet points
python main.py "VIDEO_ID" --summarizer openai --summary-type bullet_points
```

### 3. Multi-language Support

```bash
# Try Spanish first, then English
python main.py "VIDEO_ID" --languages es en

# Save transcript in SRT format
python main.py "VIDEO_ID" --languages fr de en --format srt
```

### 4. Hugging Face Local Processing

```bash
# Use BART model for summarization
python main.py "VIDEO_ID" --summarizer huggingface

# Use custom model
python main.py "VIDEO_ID" --summarizer huggingface --huggingface-model "t5-base"
```

### 5. Custom Output and Settings

```bash
# Custom output directory and extractive summary
python main.py "VIDEO_ID" \
  --output-dir "./my_transcripts" \
  --summarizer extractive \
  --num-sentences 3 \
  --format json
```

## Configuration

Edit `config.json` to set default values:

```json
{
  "openai_api_key": "your-api-key-here",
  "default_settings": {
    "transcript_languages": ["en", "en-US", "en-GB"],
    "allow_auto_generated": true,
    "default_summarizer": "extractive",
    "output_format": "txt",
    "output_directory": "./data_output"
  },
  "openai_settings": {
    "model": "gpt-3.5-turbo",
    "temperature": 0.3,
    "default_summary_type": "detailed"
  }
}
```

## Programmatic Usage

You can also use the modules directly in your Python code:

```python
from modules.transcript_downloader import TranscriptDownloader
from modules.text_summarizer import SummarizerFactory

# Download transcript
downloader = TranscriptDownloader()
transcript_data = downloader.download_transcript("VIDEO_URL")

# Generate summary
summarizer = SummarizerFactory.create_summarizer('extractive')
summary = summarizer.summarize(transcript_data['transcript_text'])

print(f"Original: {transcript_data['word_count']} words")
print(f"Summary: {summary['word_count']} words")
print(f"Summary text: {summary['summary']}")
```

## Project Structure

```
YouTube-Video-Processor/
├── main.py                 # Main CLI application
├── config.json             # Configuration file
├── requirements.txt        # Python dependencies
├── modules/
│   ├── __init__.py
│   ├── transcript_downloader.py  # YouTube transcript downloading
│   └── text_summarizer.py        # Text summarization methods
├── examples/
│   └── example_usage.py    # Usage examples
├── data_output/            # Default output directory
├── logs/                   # Log files
└── tests/                  # Test files (if any)
```

## Summarization Methods

### 1. Extractive Summarization
- **Pros**: Fast, no API required, works offline
- **Cons**: Limited creativity, may miss context
- **Best for**: Quick overviews, when API access is limited

### 2. OpenAI GPT
- **Pros**: High quality, contextual understanding, multiple summary types
- **Cons**: Requires API key, costs money, internet required
- **Best for**: High-quality summaries, detailed analysis

### 3. Hugging Face Transformers
- **Pros**: Local processing, no API costs, good quality
- **Cons**: Requires more computational resources, slower
- **Best for**: Privacy-sensitive content, offline processing

## Troubleshooting

### Common Issues

1. **"No transcript available"**
   - The video may not have transcripts enabled
   - Try enabling auto-generated transcripts: remove `--no-auto-generated`

2. **OpenAI API errors**
   - Check your API key is valid and has credit
   - Verify the API key is set in environment or config.json

3. **Hugging Face model errors**
   - Ensure you have sufficient RAM (models can be large)
   - Try a smaller model like `"t5-small"`

4. **Import errors**
   - Install all requirements: `pip install -r requirements.txt`
   - For Hugging Face: `pip install transformers torch`

### Performance Tips

- Use extractive summarization for fast processing
- For long videos, consider chunking the text
- Use `--verbose` flag to see detailed progress

## Contributing

Feel free to contribute by:
- Adding new summarization methods
- Improving error handling
- Adding support for more output formats
- Writing tests

## License

This project is open source. Feel free to use and modify as needed.

## Disclaimer

This tool is for educational and research purposes. Respect YouTube's terms of service and copyright laws when using transcripts.