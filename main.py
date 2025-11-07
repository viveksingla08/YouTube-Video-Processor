#!/usr/bin/env python3
"""
YouTube Video Transcript Downloader and Summarizer

Main application script that provides a command-line interface for downloading
YouTube video transcripts and generating summaries using various AI models.

Usage:
    python main.py <video_url> [options]

Examples:
    python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    python main.py "dQw4w9WgXcQ" --summarizer openai --summary-type brief
    python main.py "https://youtu.be/dQw4w9WgXcQ" --output-dir ./output --format json
"""

import argparse
import sys
import os
import json
from pathlib import Path
from datetime import datetime
import logging

# Add modules directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from modules.transcript_downloader import TranscriptDownloader
from modules.text_summarizer import SummarizerFactory

# Configure logging
def setup_logging(log_level='INFO'):
    """Set up logging configuration."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = log_dir / f'youtube_processor_{timestamp}.log'
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)


def load_config(config_file='config.json'):
    """Load configuration from file."""
    config_path = Path(config_file)
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    return {}


def create_output_filename(video_id, base_name='transcript'):
    """Create output filename with timestamp."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f"{base_name}_{video_id}_{timestamp}"


def main():
    """Main application function."""
    parser = argparse.ArgumentParser(
        description='Download YouTube video transcripts and generate summaries',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  %(prog)s "dQw4w9WgXcQ" --summarizer openai --summary-type brief
  %(prog)s "https://youtu.be/dQw4w9WgXcQ" --output-dir ./output --format json
  %(prog)s "video_id" --languages en es fr --no-summary
        """
    )
    
    # Required arguments
    parser.add_argument(
        'video_url',
        help='YouTube video URL or video ID'
    )
    
    # Output options
    parser.add_argument(
        '--output-dir', '-o',
        default='./data_output',
        help='Output directory for files (default: ./data_output)'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['txt', 'json', 'srt'],
        default='txt',
        help='Output format for transcript (default: txt)'
    )
    
    # Transcript options
    parser.add_argument(
        '--languages', '-l',
        nargs='+',
        default=['en'],
        help='Preferred transcript languages in order (default: en)'
    )
    
    parser.add_argument(
        '--no-auto-generated',
        action='store_true',
        help='Skip auto-generated transcripts'
    )
    
    # Summarization options
    parser.add_argument(
        '--no-summary',
        action='store_true',
        help='Skip summary generation'
    )
    
    parser.add_argument(
        '--summarizer',
        choices=['openai', 'azure-openai', 'extractive', 'huggingface'],
        default='extractive',
        help='Summarization method (default: extractive)'
    )
    
    parser.add_argument(
        '--summary-type',
        choices=['brief', 'detailed', 'bullet_points', 'key_insights'],
        default='detailed',
        help='Type of summary for OpenAI (default: detailed)'
    )
    
    parser.add_argument(
        '--max-summary-length',
        type=int,
        help='Maximum length of summary (characters for extractive, tokens for others)'
    )
    
    parser.add_argument(
        '--num-sentences',
        type=int,
        help='Number of sentences for extractive summary'
    )
    
    # Model options
    parser.add_argument(
        '--openai-model',
        default='gpt-3.5-turbo',
        help='OpenAI model to use (default: gpt-3.5-turbo)'
    )
    
    parser.add_argument(
        '--azure-endpoint',
        help='Azure OpenAI endpoint URL'
    )
    
    parser.add_argument(
        '--azure-api-version',
        default='2024-02-15-preview',
        help='Azure OpenAI API version (default: 2024-02-15-preview)'
    )
    
    parser.add_argument(
        '--huggingface-model',
        default='facebook/bart-large-cnn',
        help='Hugging Face model to use (default: facebook/bart-large-cnn)'
    )
    
    # Configuration
    parser.add_argument(
        '--config',
        default='config.json',
        help='Configuration file path (default: config.json)'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Set up logging
    if args.verbose:
        log_level = 'DEBUG'
    else:
        log_level = args.log_level
    
    logger = setup_logging(log_level)
    
    try:
        # Load configuration
        config = load_config(args.config)
        logger.info(f"Loaded configuration from {args.config}")
        
        # Create output directory
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize transcript downloader
        logger.info("Initializing transcript downloader...")
        downloader = TranscriptDownloader()
        
        # Download transcript
        logger.info(f"Downloading transcript for: {args.video_url}")
        transcript_data = downloader.download_transcript(
            args.video_url,
            languages=args.languages,
            auto_generated=not args.no_auto_generated
        )
        
        logger.info(f"Successfully downloaded transcript:")
        logger.info(f"  Video ID: {transcript_data['video_id']}")
        logger.info(f"  Language: {transcript_data['language']}")
        logger.info(f"  Word count: {transcript_data['word_count']}")
        logger.info(f"  Duration: {transcript_data['duration_seconds']:.2f} seconds")
        
        # Save transcript
        output_filename = create_output_filename(transcript_data['video_id'])
        transcript_file = downloader.save_transcript(
            transcript_data,
            str(output_dir / output_filename),
            args.format
        )
        
        logger.info(f"Transcript saved to: {transcript_file}")
        
        # Generate summary if requested
        if not args.no_summary:
            logger.info(f"Generating summary using {args.summarizer} method...")
            
            try:
                # Prepare summarizer kwargs
                summarizer_kwargs = {}
                
                if args.summarizer in ['openai', 'azure-openai']:
                    if args.summarizer == 'azure-openai':
                        summarizer_kwargs['api_key'] = config.get('azure_openai_api_key')
                        summarizer_kwargs['azure_endpoint'] = args.azure_endpoint or config.get('azure_openai_endpoint')
                        summarizer_kwargs['api_version'] = args.azure_api_version or config.get('azure_openai_api_version')
                    else:
                        summarizer_kwargs['api_key'] = config.get('openai_api_key')
                    
                    summarizer_kwargs['model'] = args.openai_model
                    
                elif args.summarizer == 'huggingface':
                    summarizer_kwargs['model_name'] = args.huggingface_model
                
                # Create summarizer
                summarizer = SummarizerFactory.create_summarizer(
                    args.summarizer,
                    **summarizer_kwargs
                )
                
                # Prepare summary kwargs
                summary_kwargs = {}
                
                if args.max_summary_length:
                    if args.summarizer == 'extractive':
                        summary_kwargs['max_length'] = args.max_summary_length
                    else:
                        summary_kwargs['max_length'] = args.max_summary_length
                
                if args.num_sentences and args.summarizer == 'extractive':
                    summary_kwargs['num_sentences'] = args.num_sentences
                
                if args.summarizer == 'openai':
                    summary_kwargs['summary_type'] = args.summary_type
                
                # Generate summary
                summary_result = summarizer.summarize(
                    transcript_data['transcript_text'],
                    **summary_kwargs
                )
                
                logger.info(f"Summary generated successfully:")
                logger.info(f"  Original length: {summary_result['original_length']} characters")
                logger.info(f"  Summary length: {summary_result['summary_length']} characters")
                logger.info(f"  Compression ratio: {summary_result['compression_ratio']:.2f}x")
                
                # Create combined result
                combined_result = {
                    'transcript': transcript_data,
                    'summary': summary_result,
                    'metadata': {
                        'processed_at': datetime.now().isoformat(),
                        'summarizer_used': args.summarizer,
                        'configuration': {
                            'languages': args.languages,
                            'auto_generated_allowed': not args.no_auto_generated,
                            'summary_type': args.summary_type if args.summarizer == 'openai' else None,
                            'max_summary_length': args.max_summary_length,
                            'num_sentences': args.num_sentences
                        }
                    }
                }
                
                # Save summary
                summary_filename = create_output_filename(transcript_data['video_id'], 'summary')
                summary_file = output_dir / f"{summary_filename}.json"
                
                with open(summary_file, 'w', encoding='utf-8') as f:
                    json.dump(combined_result, f, indent=2, ensure_ascii=False)
                
                logger.info(f"Complete results saved to: {summary_file}")
                
                # Print summary to console
                print("\n" + "="*80)
                print("SUMMARY")
                print("="*80)
                print(summary_result['summary'])
                print("="*80)
                
                # Print statistics
                print(f"\nStatistics:")
                print(f"  Video: {transcript_data['video_url']}")
                print(f"  Language: {transcript_data['language']}")
                print(f"  Duration: {transcript_data['duration_seconds']:.2f} seconds")
                print(f"  Original words: {transcript_data['word_count']}")
                print(f"  Summary words: {summary_result['word_count']}")
                print(f"  Compression: {summary_result['compression_ratio']:.2f}x")
                print(f"  Method: {args.summarizer}")
                
            except Exception as e:
                logger.error(f"Error generating summary: {str(e)}")
                logger.info("Continuing without summary...")
        
        logger.info("Processing completed successfully!")
        
    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()