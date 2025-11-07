"""
YouTube Transcript Downloader Module

This module provides functionality to download transcripts from YouTube videos
using the youtube-transcript-api library.
"""

import re
import logging
from typing import List, Dict, Optional, Union
try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api.formatters import TextFormatter
except ImportError:
    # Fallback for different API versions
    YouTubeTranscriptApi = None
    TextFormatter = None
import json
from urllib.parse import urlparse, parse_qs

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranscriptDownloader:
    """Class to handle YouTube video transcript downloading."""
    
    def __init__(self):
        self.formatter = TextFormatter() if TextFormatter else None
        self.api = YouTubeTranscriptApi() if YouTubeTranscriptApi else None
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """
        Extract video ID from various YouTube URL formats.
        
        Args:
            url (str): YouTube video URL
            
        Returns:
            str: Video ID if found, None otherwise
        """
        # Handle different YouTube URL formats
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]+)',
            r'youtube\.com\/v\/([a-zA-Z0-9_-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        # If URL is already just a video ID
        if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
            return url
            
        return None
    
    def get_available_languages(self, video_id: str) -> List[str]:
        """
        Get list of available transcript languages for a video.
        
        Args:
            video_id (str): YouTube video ID
            
        Returns:
            List[str]: List of available language codes
        """
        try:
            # Try to get transcripts in different languages to determine what's available
            common_languages = ['en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh']
            available = []
            
            for lang in common_languages:
                try:
                    YouTubeTranscriptApi.get_transcript(video_id, languages=[lang])
                    available.append(lang)
                except:
                    continue
            
            # If none found with specific languages, try default
            if not available:
                try:
                    YouTubeTranscriptApi.get_transcript(video_id)
                    available = ['default']
                except:
                    pass
                    
            return available
        
        except Exception as e:
            logger.error(f"Error getting available languages for video {video_id}: {str(e)}")
            return []
    
    def download_transcript(self, 
                          video_url_or_id: str, 
                          languages: Optional[List[str]] = None,
                          auto_generated: bool = True) -> Dict:
        """
        Download transcript from YouTube video.
        
        Args:
            video_url_or_id (str): YouTube video URL or video ID
            languages (List[str], optional): Preferred languages in order of preference
            auto_generated (bool): Whether to accept auto-generated transcripts
            
        Returns:
            Dict: Dictionary containing transcript data and metadata
        """
        if self.api is None:
            raise ImportError("youtube-transcript-api not properly installed")
            
        video_id = self.extract_video_id(video_url_or_id)
        if not video_id:
            raise ValueError(f"Could not extract video ID from: {video_url_or_id}")
        
        try:
            # Default language preference
            if not languages:
                languages = ['en', 'en-US', 'en-GB']
            
            transcript_data = None
            language_used = None
            
            # Try to get transcript using the fetch method
            fetched_transcript = None
            try:
                fetched_transcript = self.api.fetch(video_id)
                language_used = fetched_transcript.language_code if hasattr(fetched_transcript, 'language_code') else 'auto-detected'
            except Exception as e:
                raise Exception(f"No transcript available for this video: {str(e)}")
            
            # Convert to raw data format
            transcript_data = []
            if hasattr(fetched_transcript, 'snippets'):
                for snippet in fetched_transcript.snippets:
                    transcript_data.append({
                        'text': snippet.text,
                        'start': snippet.start,
                        'duration': snippet.duration
                    })
            elif hasattr(fetched_transcript, 'to_raw_data'):
                transcript_data = fetched_transcript.to_raw_data()
            
            # Format transcript as plain text
            if self.formatter and TextFormatter and hasattr(self.formatter, 'format_transcript'):
                try:
                    formatted_text = self.formatter.format_transcript(transcript_data)
                except:
                    # Manual formatting fallback
                    formatted_text = ' '.join([entry['text'] for entry in transcript_data])
            else:
                # Manual formatting
                formatted_text = ' '.join([entry['text'] for entry in transcript_data])
            
            # Create result dictionary
            result = {
                'video_id': video_id,
                'video_url': f'https://www.youtube.com/watch?v={video_id}',
                'language': language_used,
                'transcript_raw': transcript_data,
                'transcript_text': formatted_text,
                'word_count': len(formatted_text.split()),
                'duration_seconds': transcript_data[-1]['start'] + transcript_data[-1]['duration'] if transcript_data else 0,
                'available_languages': self.get_available_languages(video_id)
            }
            
            logger.info(f"Successfully downloaded transcript for video {video_id} in language: {language_used}")
            return result
            
        except Exception as e:
            logger.error(f"Error downloading transcript for video {video_id}: {str(e)}")
            raise
    
    def save_transcript(self, transcript_data: Dict, output_path: str, format: str = 'txt') -> str:
        """
        Save transcript to file.
        
        Args:
            transcript_data (Dict): Transcript data from download_transcript
            output_path (str): Output file path (without extension)
            format (str): Output format ('txt', 'json', 'srt')
            
        Returns:
            str: Path to saved file
        """
        if format == 'txt':
            file_path = f"{output_path}.txt"
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Video ID: {transcript_data['video_id']}\n")
                f.write(f"Video URL: {transcript_data['video_url']}\n")
                f.write(f"Language: {transcript_data['language']}\n")
                f.write(f"Word Count: {transcript_data['word_count']}\n")
                f.write(f"Duration: {transcript_data['duration_seconds']:.2f} seconds\n")
                f.write("-" * 50 + "\n\n")
                f.write(transcript_data['transcript_text'])
        
        elif format == 'json':
            file_path = f"{output_path}.json"
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(transcript_data, f, indent=2, ensure_ascii=False)
        
        elif format == 'srt':
            file_path = f"{output_path}.srt"
            with open(file_path, 'w', encoding='utf-8') as f:
                for i, entry in enumerate(transcript_data['transcript_raw'], 1):
                    start_time = self._seconds_to_srt_time(entry['start'])
                    end_time = self._seconds_to_srt_time(entry['start'] + entry['duration'])
                    f.write(f"{i}\n")
                    f.write(f"{start_time} --> {end_time}\n")
                    f.write(f"{entry['text']}\n\n")
        
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Transcript saved to: {file_path}")
        return file_path
    
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """Convert seconds to SRT time format (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"


# Example usage function
def main():
    """Example usage of the TranscriptDownloader class."""
    downloader = TranscriptDownloader()
    
    # Example video URL
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Rick Roll for testing
    
    try:
        # Download transcript
        transcript_data = downloader.download_transcript(video_url)
        
        print(f"Downloaded transcript for: {transcript_data['video_url']}")
        print(f"Language: {transcript_data['language']}")
        print(f"Word count: {transcript_data['word_count']}")
        print(f"Duration: {transcript_data['duration_seconds']:.2f} seconds")
        print(f"Available languages: {transcript_data['available_languages']}")
        print("\nFirst 500 characters of transcript:")
        print(transcript_data['transcript_text'][:500] + "...")
        
        # Save transcript
        output_path = "../data_output/transcript"
        saved_file = downloader.save_transcript(transcript_data, output_path, 'txt')
        print(f"\nTranscript saved to: {saved_file}")
        
    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()