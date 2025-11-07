#!/usr/bin/env python3
"""
Example usage script for YouTube Video Processor

This script demonstrates various ways to use the YouTube video transcript
downloader and summarizer with different options and configurations.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from modules.transcript_downloader import TranscriptDownloader
from modules.text_summarizer import SummarizerFactory


def example_1_basic_usage():
    """Example 1: Basic transcript download and extractive summary."""
    print("Example 1: Basic Usage (Extractive Summary)")
    print("=" * 50)
    
    # Initialize components
    downloader = TranscriptDownloader()
    summarizer = SummarizerFactory.create_summarizer('extractive')
    
    # Example video URL (replace with actual video)
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    try:
        # Download transcript
        print(f"Downloading transcript from: {video_url}")
        transcript_data = downloader.download_transcript(video_url)
        
        print(f"✓ Downloaded transcript:")
        print(f"  Video ID: {transcript_data['video_id']}")
        print(f"  Language: {transcript_data['language']}")
        print(f"  Word count: {transcript_data['word_count']}")
        print(f"  Duration: {transcript_data['duration_seconds']:.2f} seconds")
        
        # Generate summary
        print(f"\nGenerating extractive summary...")
        summary_result = summarizer.summarize(
            transcript_data['transcript_text'],
            num_sentences=3
        )
        
        print(f"✓ Summary generated:")
        print(f"  Compression ratio: {summary_result['compression_ratio']:.2f}x")
        print(f"  Summary: {summary_result['summary'][:200]}...")
        
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\n")


def example_2_openai_summary():
    """Example 2: Using OpenAI for summary generation."""
    print("Example 2: OpenAI Summary (requires API key)")
    print("=" * 50)
    
    try:
        # Check if API key is available
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("⚠ OpenAI API key not found in environment variables.")
            print("Set OPENAI_API_KEY environment variable to use this example.")
            return
        
        downloader = TranscriptDownloader()
        summarizer = SummarizerFactory.create_summarizer('openai', api_key=api_key)
        
        # Use a shorter video for testing
        video_id = "dQw4w9WgXcQ"  # Replace with actual video ID
        
        print(f"Downloading transcript for video ID: {video_id}")
        transcript_data = downloader.download_transcript(video_id)
        
        # Generate different types of summaries
        summary_types = ['brief', 'detailed', 'bullet_points']
        
        for summary_type in summary_types:
            print(f"\nGenerating {summary_type} summary...")
            summary_result = summarizer.summarize(
                transcript_data['transcript_text'],
                summary_type=summary_type,
                max_length=150
            )
            
            print(f"✓ {summary_type.title()} Summary:")
            print(f"  {summary_result['summary'][:200]}...")
            print(f"  Tokens used: {summary_result.get('tokens_used', 'N/A')}")
    
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\n")


def example_3_huggingface_summary():
    """Example 3: Using Hugging Face transformers for summary."""
    print("Example 3: Hugging Face Summary (requires transformers)")
    print("=" * 50)
    
    try:
        downloader = TranscriptDownloader()
        summarizer = SummarizerFactory.create_summarizer('huggingface')
        
        video_id = "dQw4w9WgXcQ"  # Replace with actual video ID
        
        print(f"Downloading transcript for video ID: {video_id}")
        transcript_data = downloader.download_transcript(video_id)
        
        print(f"Generating Hugging Face summary...")
        summary_result = summarizer.summarize(
            transcript_data['transcript_text'],
            max_length=100,
            min_length=30
        )
        
        print(f"✓ Summary generated:")
        print(f"  Model: {summary_result['model_used']}")
        print(f"  Compression ratio: {summary_result['compression_ratio']:.2f}x")
        print(f"  Summary: {summary_result['summary']}")
    
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Note: This example requires 'transformers' and 'torch' packages.")
    
    print("\n")


def example_4_batch_processing():
    """Example 4: Processing multiple videos."""
    print("Example 4: Batch Processing")
    print("=" * 50)
    
    # List of video URLs/IDs to process
    video_urls = [
        "dQw4w9WgXcQ",
        # Add more video IDs here
    ]
    
    downloader = TranscriptDownloader()
    summarizer = SummarizerFactory.create_summarizer('extractive')
    
    results = []
    
    for i, video_url in enumerate(video_urls, 1):
        try:
            print(f"Processing video {i}/{len(video_urls)}: {video_url}")
            
            # Download transcript
            transcript_data = downloader.download_transcript(video_url)
            
            # Generate summary
            summary_result = summarizer.summarize(
                transcript_data['transcript_text'],
                num_sentences=2
            )
            
            # Store results
            result = {
                'video_id': transcript_data['video_id'],
                'video_url': transcript_data['video_url'],
                'language': transcript_data['language'],
                'word_count': transcript_data['word_count'],
                'summary': summary_result['summary'],
                'compression_ratio': summary_result['compression_ratio']
            }
            
            results.append(result)
            print(f"✓ Processed: {result['video_id']}")
            
        except Exception as e:
            print(f"✗ Error processing {video_url}: {str(e)}")
    
    # Print summary of results
    print(f"\nBatch processing complete:")
    print(f"Processed {len(results)} videos successfully")
    for result in results:
        print(f"  {result['video_id']}: {result['word_count']} words -> {len(result['summary'])} chars")
    
    print("\n")


def example_5_custom_languages():
    """Example 5: Working with different languages."""
    print("Example 5: Multiple Language Support")
    print("=" * 50)
    
    downloader = TranscriptDownloader()
    
    # Example video ID - replace with one that has multiple language transcripts
    video_id = "dQw4w9WgXcQ"
    
    try:
        # Check available languages
        print(f"Checking available languages for video: {video_id}")
        available_languages = downloader.get_available_languages(video_id)
        print(f"Available languages: {available_languages}")
        
        # Try to get transcript in preferred languages
        preferred_languages = ['es', 'fr', 'de', 'en']  # Spanish, French, German, English
        
        print(f"Trying to get transcript in preferred order: {preferred_languages}")
        transcript_data = downloader.download_transcript(
            video_id,
            languages=preferred_languages
        )
        
        print(f"✓ Got transcript in: {transcript_data['language']}")
        print(f"  Word count: {transcript_data['word_count']}")
        print(f"  First 100 characters: {transcript_data['transcript_text'][:100]}...")
        
        # Save in different formats
        output_formats = ['txt', 'json', 'srt']
        for format_type in output_formats:
            output_path = f"../data_output/example_multilang_{video_id}"
            saved_file = downloader.save_transcript(transcript_data, output_path, format_type)
            print(f"✓ Saved as {format_type}: {saved_file}")
    
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\n")


def example_6_full_workflow():
    """Example 6: Complete workflow with error handling and file output."""
    print("Example 6: Complete Workflow")
    print("=" * 50)
    
    import json
    from datetime import datetime
    
    # Configuration
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    output_dir = Path("../data_output/examples")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize components
    downloader = TranscriptDownloader()
    extractive_summarizer = SummarizerFactory.create_summarizer('extractive')
    
    try:
        # Step 1: Download transcript
        print("Step 1: Downloading transcript...")
        transcript_data = downloader.download_transcript(video_url)
        
        # Step 2: Save original transcript
        print("Step 2: Saving transcript...")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_filename = f"complete_example_{transcript_data['video_id']}_{timestamp}"
        
        transcript_file = downloader.save_transcript(
            transcript_data,
            str(output_dir / base_filename),
            'txt'
        )
        
        # Step 3: Generate multiple summaries
        print("Step 3: Generating summaries...")
        summaries = {}
        
        # Brief extractive summary
        brief_summary = extractive_summarizer.summarize(
            transcript_data['transcript_text'],
            num_sentences=2
        )
        summaries['brief_extractive'] = brief_summary
        
        # Detailed extractive summary
        detailed_summary = extractive_summarizer.summarize(
            transcript_data['transcript_text'],
            num_sentences=5
        )
        summaries['detailed_extractive'] = detailed_summary
        
        # Step 4: Create comprehensive results
        print("Step 4: Compiling results...")
        complete_results = {
            'metadata': {
                'processed_at': datetime.now().isoformat(),
                'video_url': transcript_data['video_url'],
                'video_id': transcript_data['video_id'],
                'processing_notes': 'Complete workflow example'
            },
            'transcript': transcript_data,
            'summaries': summaries,
            'statistics': {
                'original_word_count': transcript_data['word_count'],
                'brief_summary_compression': summaries['brief_extractive']['compression_ratio'],
                'detailed_summary_compression': summaries['detailed_extractive']['compression_ratio']
            }
        }
        
        # Step 5: Save complete results
        results_file = output_dir / f"{base_filename}_complete.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(complete_results, f, indent=2, ensure_ascii=False)
        
        print("✓ Workflow completed successfully!")
        print(f"  Transcript saved: {transcript_file}")
        print(f"  Complete results: {results_file}")
        print(f"  Original: {transcript_data['word_count']} words")
        print(f"  Brief summary: {summaries['brief_extractive']['word_count']} words")
        print(f"  Detailed summary: {summaries['detailed_extractive']['word_count']} words")
        
    except Exception as e:
        print(f"Error in workflow: {str(e)}")
    
    print("\n")


def main():
    """Run all examples."""
    print("YouTube Video Processor - Example Usage")
    print("=" * 60)
    print("This script demonstrates various features of the YouTube Video Processor.")
    print("Note: Some examples require API keys or additional packages.\n")
    
    # Run examples
    example_1_basic_usage()
    example_2_openai_summary()
    example_3_huggingface_summary()
    example_4_batch_processing()
    example_5_custom_languages()
    example_6_full_workflow()
    
    print("All examples completed!")
    print("\nTo use the main application, run:")
    print("  python main.py <video_url> [options]")
    print("\nFor help with options, run:")
    print("  python main.py --help")


if __name__ == "__main__":
    main()