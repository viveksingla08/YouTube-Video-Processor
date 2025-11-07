#!/usr/bin/env python3
"""
Batch Processing Script for YouTube Video Processor

This script allows you to process multiple YouTube videos from a list,
either provided as a file or as command line arguments.
"""

import argparse
import sys
import json
import csv
from pathlib import Path
from datetime import datetime
import subprocess
import time

def read_video_list(file_path):
    """Read video URLs/IDs from a file."""
    videos = []
    file_path = Path(file_path)
    
    if file_path.suffix.lower() == '.json':
        with open(file_path, 'r') as f:
            data = json.load(f)
            if isinstance(data, list):
                videos = data
            elif isinstance(data, dict) and 'videos' in data:
                videos = data['videos']
    
    elif file_path.suffix.lower() == '.csv':
        with open(file_path, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if row:  # Skip empty rows
                    videos.append(row[0])  # Take first column
    
    else:  # Plain text file
        with open(file_path, 'r') as f:
            videos = [line.strip() for line in f if line.strip()]
    
    return videos

def process_video(video_url, args):
    """Process a single video using the main script."""
    cmd = ['python', 'main.py', video_url]
    
    # Add arguments
    if args.output_dir:
        cmd.extend(['--output-dir', args.output_dir])
    
    if args.format:
        cmd.extend(['--format', args.format])
    
    if args.languages:
        cmd.extend(['--languages'] + args.languages)
    
    if args.no_auto_generated:
        cmd.append('--no-auto-generated')
    
    if args.no_summary:
        cmd.append('--no-summary')
    
    if args.summarizer:
        cmd.extend(['--summarizer', args.summarizer])
    
    if args.summary_type:
        cmd.extend(['--summary-type', args.summary_type])
    
    if args.max_summary_length:
        cmd.extend(['--max-summary-length', str(args.max_summary_length)])
    
    if args.num_sentences:
        cmd.extend(['--num-sentences', str(args.num_sentences)])
    
    if args.openai_model:
        cmd.extend(['--openai-model', args.openai_model])
    
    if hasattr(args, 'azure_endpoint') and args.azure_endpoint:
        cmd.extend(['--azure-endpoint', args.azure_endpoint])
    
    if hasattr(args, 'azure_api_version') and args.azure_api_version:
        cmd.extend(['--azure-api-version', args.azure_api_version])
    
    if args.huggingface_model:
        cmd.extend(['--huggingface-model', args.huggingface_model])
    
    if args.config:
        cmd.extend(['--config', args.config])
    
    if args.verbose:
        cmd.append('--verbose')
    
    # Run the command
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)  # 5 min timeout
        return {
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'stdout': '',
            'stderr': 'Process timed out after 5 minutes',
            'returncode': -1
        }
    except Exception as e:
        return {
            'success': False,
            'stdout': '',
            'stderr': str(e),
            'returncode': -1
        }

def main():
    """Main batch processing function."""
    parser = argparse.ArgumentParser(
        description='Batch process multiple YouTube videos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --file videos.txt --summarizer extractive
  %(prog)s --videos "VIDEO1" "VIDEO2" "VIDEO3" --format json
  %(prog)s --file videos.csv --summarizer openai --summary-type brief
        """
    )
    
    # Input options
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        '--file', '-f',
        help='File containing video URLs/IDs (txt, csv, or json)'
    )
    group.add_argument(
        '--videos', '-v',
        nargs='+',
        help='List of video URLs/IDs'
    )
    
    # Processing options (same as main.py)
    parser.add_argument('--output-dir', '-o', help='Output directory')
    parser.add_argument('--format', choices=['txt', 'json', 'srt'], help='Output format')
    parser.add_argument('--languages', '-l', nargs='+', help='Preferred languages')
    parser.add_argument('--no-auto-generated', action='store_true', help='Skip auto-generated transcripts')
    parser.add_argument('--no-summary', action='store_true', help='Skip summary generation')
    parser.add_argument('--summarizer', choices=['openai', 'azure-openai', 'extractive', 'huggingface'], help='Summarization method')
    parser.add_argument('--summary-type', choices=['brief', 'detailed', 'bullet_points', 'key_insights'], help='Summary type')
    parser.add_argument('--max-summary-length', type=int, help='Maximum summary length')
    parser.add_argument('--num-sentences', type=int, help='Number of sentences for extractive summary')
    parser.add_argument('--openai-model', help='OpenAI model to use')
    parser.add_argument('--azure-endpoint', help='Azure OpenAI endpoint URL')
    parser.add_argument('--azure-api-version', help='Azure OpenAI API version')
    parser.add_argument('--huggingface-model', help='Hugging Face model to use')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
    
    # Batch processing options
    parser.add_argument('--delay', type=float, default=1.0, help='Delay between requests (seconds)')
    parser.add_argument('--max-failures', type=int, default=5, help='Maximum failures before stopping')
    parser.add_argument('--continue-on-error', action='store_true', help='Continue processing on errors')
    parser.add_argument('--report', help='Save processing report to file')
    
    args = parser.parse_args()
    
    # Get video list
    if args.file:
        try:
            videos = read_video_list(args.file)
            print(f"Loaded {len(videos)} videos from {args.file}")
        except Exception as e:
            print(f"Error reading file {args.file}: {str(e)}")
            sys.exit(1)
    else:
        videos = args.videos
    
    if not videos:
        print("No videos to process")
        sys.exit(1)
    
    # Initialize tracking
    results = []
    failures = 0
    start_time = datetime.now()
    
    print(f"Starting batch processing of {len(videos)} videos...")
    print(f"Delay between requests: {args.delay}s")
    print(f"Max failures allowed: {args.max_failures}")
    print("=" * 60)
    
    # Process videos
    for i, video in enumerate(videos, 1):
        print(f"\n[{i}/{len(videos)}] Processing: {video}")
        
        # Process video
        result = process_video(video, args)
        
        # Track results
        video_result = {
            'video': video,
            'index': i,
            'timestamp': datetime.now().isoformat(),
            'success': result['success'],
            'returncode': result['returncode'],
            'stdout': result['stdout'],
            'stderr': result['stderr']
        }
        results.append(video_result)
        
        # Handle result
        if result['success']:
            print(f"✓ Success: {video}")
            if args.verbose and result['stdout']:
                print(result['stdout'])
        else:
            failures += 1
            print(f"✗ Failed: {video}")
            print(f"  Error: {result['stderr']}")
            
            if not args.continue_on_error and failures >= args.max_failures:
                print(f"\nStopping after {failures} failures (max: {args.max_failures})")
                break
        
        # Delay between requests (except for last one)
        if i < len(videos) and args.delay > 0:
            time.sleep(args.delay)
    
    # Summary
    end_time = datetime.now()
    duration = end_time - start_time
    successful = sum(1 for r in results if r['success'])
    
    print("\n" + "=" * 60)
    print("BATCH PROCESSING COMPLETE")
    print("=" * 60)
    print(f"Total videos: {len(videos)}")
    print(f"Processed: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {len(results) - successful}")
    print(f"Duration: {duration}")
    print(f"Average time per video: {duration.total_seconds() / len(results):.2f}s")
    
    # Save report
    if args.report:
        report_data = {
            'summary': {
                'total_videos': len(videos),
                'processed': len(results),
                'successful': successful,
                'failed': len(results) - successful,
                'duration_seconds': duration.total_seconds(),
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat()
            },
            'settings': {
                'delay': args.delay,
                'max_failures': args.max_failures,
                'continue_on_error': args.continue_on_error,
                'summarizer': args.summarizer,
                'format': args.format
            },
            'results': results
        }
        
        with open(args.report, 'w') as f:
            json.dump(report_data, f, indent=2)
        print(f"Report saved to: {args.report}")
    
    # Exit with error code if there were failures
    if len(results) - successful > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()