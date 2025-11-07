#!/usr/bin/env python3
"""
Azure OpenAI Example Usage

This script demonstrates how to use Azure OpenAI with the YouTube Video Processor.
Make sure you have configured your Azure OpenAI credentials before running this example.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from modules.transcript_downloader import TranscriptDownloader
from modules.text_summarizer import SummarizerFactory


def check_azure_config():
    """Check if Azure OpenAI is properly configured."""
    api_key = os.getenv('AZURE_OPENAI_API_KEY')
    endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    
    if not api_key:
        print("⚠ AZURE_OPENAI_API_KEY environment variable not set")
        return False
    
    if not endpoint:
        print("⚠ AZURE_OPENAI_ENDPOINT environment variable not set")
        return False
    
    print("✓ Azure OpenAI configuration found")
    print(f"  Endpoint: {endpoint}")
    return True


def example_azure_openai_basic():
    """Basic Azure OpenAI summarization example."""
    print("Example: Basic Azure OpenAI Summarization")
    print("=" * 50)
    
    if not check_azure_config():
        print("Please configure Azure OpenAI credentials first.")
        print("See AZURE_OPENAI_SETUP.md for instructions.")
        return
    
    try:
        # Initialize components
        downloader = TranscriptDownloader()
        summarizer = SummarizerFactory.create_summarizer('azure-openai')
        
        # Example video (replace with actual video)
        video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        
        print(f"Downloading transcript from: {video_url}")
        transcript_data = downloader.download_transcript(video_url)
        
        print(f"✓ Downloaded transcript:")
        print(f"  Language: {transcript_data['language']}")
        print(f"  Word count: {transcript_data['word_count']}")
        
        # Generate summary using Azure OpenAI
        print(f"\nGenerating summary with Azure OpenAI...")
        summary_result = summarizer.summarize(
            transcript_data['transcript_text'],
            summary_type='detailed',
            max_length=150
        )
        
        print(f"✓ Summary generated:")
        print(f"  Provider: {summary_result['provider']}")
        print(f"  Model: {summary_result['model_used']}")
        print(f"  Compression ratio: {summary_result['compression_ratio']:.2f}x")
        print(f"  Tokens used: {summary_result.get('tokens_used', 'N/A')}")
        print(f"\nSummary:")
        print("-" * 30)
        print(summary_result['summary'])
        print("-" * 30)
        
    except Exception as e:
        print(f"Error: {str(e)}")


def example_azure_openai_multiple_types():
    """Generate multiple summary types with Azure OpenAI."""
    print("\nExample: Multiple Summary Types with Azure OpenAI")
    print("=" * 50)
    
    if not check_azure_config():
        print("Please configure Azure OpenAI credentials first.")
        return
    
    # Sample text for faster testing
    sample_text = """
    Machine learning is a powerful subset of artificial intelligence that enables computers to learn and make decisions 
    from data without being explicitly programmed for every task. There are three main categories of machine learning: 
    supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled training 
    data to teach algorithms to classify data or predict outcomes accurately. Common supervised learning algorithms 
    include linear regression, decision trees, random forests, and neural networks. Unsupervised learning finds hidden 
    patterns or intrinsic structures in input data without labeled examples. Popular unsupervised learning techniques 
    include clustering algorithms like K-means, hierarchical clustering, and dimensionality reduction methods like 
    Principal Component Analysis. Reinforcement learning trains algorithms to make sequences of decisions by rewarding 
    desired behaviors and punishing undesired ones. This approach has been successfully applied in game playing, 
    robotics, and autonomous vehicle navigation. Machine learning applications have revolutionized numerous industries 
    including healthcare for medical diagnosis, finance for fraud detection, technology for recommendation systems, 
    and transportation for route optimization. As data collection continues to grow exponentially, machine learning 
    algorithms become increasingly sophisticated and capable of solving complex real-world problems.
    """
    
    try:
        summarizer = SummarizerFactory.create_summarizer('azure-openai')
        
        summary_types = ['brief', 'detailed', 'bullet_points', 'key_insights']
        
        for summary_type in summary_types:
            print(f"\n{summary_type.title()} Summary:")
            print("-" * 30)
            
            result = summarizer.summarize(
                sample_text,
                summary_type=summary_type,
                max_length=100 if summary_type == 'brief' else 200
            )
            
            print(f"Provider: {result['provider']}")
            print(f"Tokens: {result.get('tokens_used', 'N/A')}")
            print(f"Summary:\n{result['summary']}")
            print()
        
    except Exception as e:
        print(f"Error: {str(e)}")


def example_azure_openai_with_custom_deployment():
    """Example using specific Azure OpenAI deployment."""
    print("\nExample: Custom Azure OpenAI Deployment")
    print("=" * 50)
    
    # You can specify custom deployment name, endpoint, etc.
    custom_config = {
        'api_key': os.getenv('AZURE_OPENAI_API_KEY'),
        'azure_endpoint': os.getenv('AZURE_OPENAI_ENDPOINT'),
        'api_version': '2024-02-15-preview',
        'model': 'gpt-4'  # Replace with your deployment name
    }
    
    if not all([custom_config['api_key'], custom_config['azure_endpoint']]):
        print("Please set AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT environment variables")
        return
    
    try:
        # Create summarizer with custom configuration
        summarizer = SummarizerFactory.create_summarizer('azure-openai', **custom_config)
        
        sample_text = "This is a test of Azure OpenAI custom deployment configuration."
        
        result = summarizer.summarize(
            sample_text,
            summary_type='brief',
            max_length=50
        )
        
        print(f"✓ Custom deployment test successful:")
        print(f"  Provider: {result['provider']}")
        print(f"  Model: {result['model_used']}")
        print(f"  Summary: {result['summary']}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Make sure your deployment name and configuration are correct.")


def example_cost_optimization():
    """Example showing cost optimization techniques."""
    print("\nExample: Cost Optimization Tips")
    print("=" * 50)
    
    tips = [
        "1. Use shorter max_length to reduce output tokens",
        "2. Pre-process transcripts to remove filler words",
        "3. Use gpt-3.5-turbo instead of gpt-4 for cost savings",
        "4. Batch process multiple videos to optimize API calls",
        "5. Cache results to avoid re-processing the same content",
        "6. Monitor token usage with the 'tokens_used' field"
    ]
    
    for tip in tips:
        print(f"  {tip}")
    
    # Demonstrate token monitoring
    if check_azure_config():
        try:
            summarizer = SummarizerFactory.create_summarizer('azure-openai')
            
            short_text = "This is a very short test."
            result = summarizer.summarize(short_text, max_length=20)
            
            print(f"\nToken usage example:")
            print(f"  Input text: '{short_text}'")
            print(f"  Tokens used: {result.get('tokens_used', 'N/A')}")
            print(f"  Summary: '{result['summary']}'")
            
        except Exception as e:
            print(f"\nCould not demonstrate token usage: {str(e)}")


def main():
    """Run all Azure OpenAI examples."""
    print("Azure OpenAI Examples for YouTube Video Processor")
    print("=" * 60)
    print("These examples demonstrate Azure OpenAI integration.")
    print("Make sure to configure your Azure OpenAI credentials first.\n")
    
    # Check if Azure OpenAI is configured
    if not check_azure_config():
        print("\nTo configure Azure OpenAI:")
        print("1. Set environment variables:")
        print("   $env:AZURE_OPENAI_API_KEY='your-key'")
        print("   $env:AZURE_OPENAI_ENDPOINT='https://your-resource.openai.azure.com/'")
        print("2. Or edit config.json with your Azure OpenAI credentials")
        print("3. See AZURE_OPENAI_SETUP.md for detailed instructions")
        return
    
    # Run examples
    example_azure_openai_basic()
    example_azure_openai_multiple_types()
    example_azure_openai_with_custom_deployment()
    example_cost_optimization()
    
    print("\nAll Azure OpenAI examples completed!")
    print("\nTo use Azure OpenAI in the main application:")
    print("  python main.py <video_url> --summarizer azure-openai")


if __name__ == "__main__":
    main()