# Azure OpenAI Setup Guide

This guide will help you configure the YouTube Video Processor to work with Azure OpenAI.

## Prerequisites

1. Azure subscription with access to Azure OpenAI Service
2. Deployed Azure OpenAI resource
3. At least one model deployment (e.g., GPT-3.5-turbo or GPT-4)

## Configuration Methods

### Method 1: Environment Variables (Recommended)

Set these environment variables:

**Windows (PowerShell):**
```powershell
$env:AZURE_OPENAI_API_KEY="your-api-key-here"
$env:AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
$env:AZURE_OPENAI_API_VERSION="2024-02-15-preview"
```

**Windows (Command Prompt):**
```cmd
set AZURE_OPENAI_API_KEY=your-api-key-here
set AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
set AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

**Linux/Mac:**
```bash
export AZURE_OPENAI_API_KEY="your-api-key-here"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
export AZURE_OPENAI_API_VERSION="2024-02-15-preview"
```

### Method 2: Configuration File

Edit `config.json` in the project root:

```json
{
  "azure_openai_api_key": "your-api-key-here",
  "azure_openai_endpoint": "https://your-resource.openai.azure.com/",
  "azure_openai_api_version": "2024-02-15-preview",
  "azure_openai_settings": {
    "deployment_name": "gpt-35-turbo",
    "temperature": 0.3,
    "max_tokens": null,
    "default_summary_type": "detailed"
  }
}
```

### Method 3: Command Line Arguments

```bash
python main.py "VIDEO_URL" \
  --summarizer azure-openai \
  --azure-endpoint "https://your-resource.openai.azure.com/" \
  --azure-api-version "2024-02-15-preview" \
  --openai-model "gpt-35-turbo"
```

## Finding Your Azure OpenAI Configuration

### 1. API Key
- Go to Azure Portal
- Navigate to your Azure OpenAI resource
- Go to "Keys and Endpoint" section
- Copy either Key 1 or Key 2

### 2. Endpoint URL
- In the same "Keys and Endpoint" section
- Copy the "Endpoint" URL
- Format: `https://your-resource-name.openai.azure.com/`

### 3. Deployment Name
- Go to "Model deployments" section in Azure OpenAI Studio
- Note the "Deployment name" of your model
- Common names: `gpt-35-turbo`, `gpt-4`, `gpt-35-turbo-16k`

## Usage Examples

### Basic Azure OpenAI Summary
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --summarizer azure-openai
```

### Specify Deployment Name
```bash
python main.py "VIDEO_ID" --summarizer azure-openai --openai-model "gpt-4"
```

### Different Summary Types
```bash
# Brief summary
python main.py "VIDEO_ID" --summarizer azure-openai --summary-type brief

# Bullet points
python main.py "VIDEO_ID" --summarizer azure-openai --summary-type bullet_points

# Key insights
python main.py "VIDEO_ID" --summarizer azure-openai --summary-type key_insights
```

### Batch Processing with Azure OpenAI
```bash
python batch_process.py --file videos.txt --summarizer azure-openai --summary-type detailed
```

## Programmatic Usage

```python
from modules.text_summarizer import SummarizerFactory

# Create Azure OpenAI summarizer
summarizer = SummarizerFactory.create_summarizer(
    'azure-openai',
    api_key='your-api-key',
    azure_endpoint='https://your-resource.openai.azure.com/',
    api_version='2024-02-15-preview',
    model='gpt-35-turbo'  # Your deployment name
)

# Generate summary
result = summarizer.summarize(
    transcript_text,
    summary_type='detailed',
    max_length=200
)

print(f"Summary: {result['summary']}")
print(f"Provider: {result['provider']}")  # Will show "Azure OpenAI"
```

## Troubleshooting

### Common Issues

1. **"API key not provided" error**
   - Check that your API key is set in environment variables or config.json
   - Verify the key is correct and not expired

2. **"Invalid endpoint" error**
   - Ensure the endpoint URL includes `https://` and ends with `/`
   - Check that the resource name is correct

3. **"Model not found" error**
   - Verify the deployment name matches exactly (case-sensitive)
   - Check that the model is deployed and running in Azure OpenAI Studio

4. **"Rate limit exceeded" error**
   - Azure OpenAI has rate limits based on your pricing tier
   - Add delays between requests or reduce batch size

### Testing Configuration

Run the installation test to verify Azure OpenAI setup:

```bash
python test_installation.py
```

Or test directly:

```bash
python main.py "dQw4w9WgXcQ" --summarizer azure-openai --summary-type brief --verbose
```

## Cost Considerations

- Azure OpenAI charges per token (input + output)
- Monitor usage in Azure Portal
- Consider using shorter transcripts for testing
- Use `--max-summary-length` to control output token usage

## Security Best Practices

1. **Never commit API keys to version control**
2. **Use environment variables in production**
3. **Rotate API keys regularly**
4. **Set up Azure resource locks to prevent accidental deletion**
5. **Monitor usage and set up billing alerts**

## Model Recommendations

- **gpt-35-turbo**: Good balance of cost and quality for most use cases
- **gpt-35-turbo-16k**: Better for longer transcripts (up to 16k tokens)
- **gpt-4**: Highest quality but more expensive
- **gpt-4-turbo**: Latest GPT-4 model with improved performance

Choose based on your quality requirements and budget constraints.