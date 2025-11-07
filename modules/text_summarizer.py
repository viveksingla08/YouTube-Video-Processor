"""
Text Summarization Module

This module provides functionality to summarize YouTube video transcripts
using various AI models including OpenAI GPT, local models, and simple extractive methods.
"""

import os
import logging
import json
from typing import Dict, List, Optional, Union
from abc import ABC, abstractmethod
import re
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.stem import PorterStemmer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseSummarizer(ABC):
    """Abstract base class for text summarizers."""
    
    @abstractmethod
    def summarize(self, text: str, max_length: Optional[int] = None, **kwargs) -> Dict[str, Union[str, int, float]]:
        """
        Summarize the given text.
        
        Args:
            text (str): Text to summarize
            max_length (int, optional): Maximum length of summary
            **kwargs: Additional parameters
            
        Returns:
            Dict: Summary results including text, statistics, etc.
        """
        pass


class OpenAISummarizer(BaseSummarizer):
    """OpenAI GPT-based summarizer (supports both OpenAI and Azure OpenAI)."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo", 
                 azure_endpoint: Optional[str] = None, api_version: Optional[str] = None):
        """
        Initialize OpenAI summarizer.
        
        Args:
            api_key (str, optional): API key. If None, will look for env vars
            model (str): Model to use (deployment name for Azure)
            azure_endpoint (str, optional): Azure OpenAI endpoint URL
            api_version (str, optional): Azure OpenAI API version
        """
        try:
            import openai
            self.openai = openai
        except ImportError:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
        
        # Check for Azure OpenAI configuration
        self.azure_endpoint = azure_endpoint or os.getenv('AZURE_OPENAI_ENDPOINT')
        self.api_version = api_version or os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-15-preview')
        
        if self.azure_endpoint:
            # Azure OpenAI configuration
            self.api_key = api_key or os.getenv('AZURE_OPENAI_API_KEY')
            if not self.api_key:
                raise ValueError("Azure OpenAI API key not provided and AZURE_OPENAI_API_KEY environment variable not set")
            
            self.client = openai.AzureOpenAI(
                api_key=self.api_key,
                api_version=self.api_version,
                azure_endpoint=self.azure_endpoint
            )
            self.is_azure = True
            logger.info(f"Using Azure OpenAI endpoint: {self.azure_endpoint}")
        else:
            # Regular OpenAI configuration
            self.api_key = api_key or os.getenv('OPENAI_API_KEY')
            if not self.api_key:
                raise ValueError("OpenAI API key not provided and OPENAI_API_KEY environment variable not set")
            
            self.client = openai.OpenAI(api_key=self.api_key)
            self.is_azure = False
            logger.info("Using OpenAI API")
        
        self.model = model
    
    def summarize(self, text: str, max_length: Optional[int] = None, 
                 summary_type: str = "detailed", **kwargs) -> Dict[str, Union[str, int, float]]:
        """
        Summarize text using OpenAI GPT.
        
        Args:
            text (str): Text to summarize
            max_length (int, optional): Maximum tokens for summary
            summary_type (str): Type of summary ('brief', 'detailed', 'bullet_points', 'key_insights')
            **kwargs: Additional parameters
            
        Returns:
            Dict: Summary results
        """
        try:
            # Define prompts for different summary types
            prompts = {
                'brief': "Please provide a brief summary of the main points from this YouTube video transcript:",
                'detailed': "Please provide a detailed summary of this YouTube video transcript, including main topics, key points, and important details:",
                'bullet_points': "Please summarize this YouTube video transcript as bullet points, highlighting the main topics and key takeaways:",
                'key_insights': "Please extract the key insights, main arguments, and most important information from this YouTube video transcript:"
            }
            
            prompt = prompts.get(summary_type, prompts['detailed'])
            
            # Truncate text if too long (GPT-3.5-turbo has ~4096 token limit)
            max_input_length = kwargs.get('max_input_length', 12000)  # Rough character estimate
            if len(text) > max_input_length:
                text = text[:max_input_length] + "..."
                logger.warning(f"Input text truncated to {max_input_length} characters")
            
            # Prepare messages
            messages = [
                {"role": "system", "content": "You are a helpful assistant that creates clear, concise summaries of video content."},
                {"role": "user", "content": f"{prompt}\n\n{text}"}
            ]
            
            # Set max_tokens if provided
            api_kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.3,
            }
            
            if max_length:
                api_kwargs["max_tokens"] = max_length
            
            # Call OpenAI API (works for both OpenAI and Azure OpenAI)
            response = self.client.chat.completions.create(**api_kwargs)
            
            summary_text = response.choices[0].message.content.strip()
            
            return {
                'summary': summary_text,
                'summary_length': len(summary_text),
                'word_count': len(summary_text.split()),
                'original_length': len(text),
                'compression_ratio': len(text) / len(summary_text) if len(summary_text) > 0 else 0,
                'model_used': self.model,
                'summary_type': summary_type,
                'tokens_used': response.usage.total_tokens if hasattr(response, 'usage') else None,
                'provider': 'Azure OpenAI' if self.is_azure else 'OpenAI'
            }
            
        except Exception as e:
            logger.error(f"Error in OpenAI summarization: {str(e)}")
            raise


class ExtractiveSummarizer(BaseSummarizer):
    """Simple extractive summarizer using TF-IDF and sentence scoring."""
    
    def __init__(self):
        """Initialize extractive summarizer."""
        try:
            # Download required NLTK data
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            self.stop_words = set(stopwords.words('english'))
            self.stemmer = PorterStemmer()
        except Exception as e:
            logger.warning(f"NLTK setup warning: {str(e)}")
            self.stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'])
            self.stemmer = None
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        return text
    
    def _calculate_sentence_scores(self, sentences: List[str]) -> List[tuple]:
        """
        Calculate importance scores for sentences using word frequency.
        
        Args:
            sentences (List[str]): List of sentences
            
        Returns:
            List[tuple]: List of (sentence, score) tuples
        """
        # Create word frequency map
        word_freq = Counter()
        
        for sentence in sentences:
            words = word_tokenize(sentence.lower())
            for word in words:
                if word.isalnum() and word not in self.stop_words:
                    if self.stemmer:
                        word = self.stemmer.stem(word)
                    word_freq[word] += 1
        
        # Calculate sentence scores
        sentence_scores = []
        for sentence in sentences:
            words = word_tokenize(sentence.lower())
            score = 0
            word_count = 0
            
            for word in words:
                if word.isalnum() and word not in self.stop_words:
                    if self.stemmer:
                        word = self.stemmer.stem(word)
                    score += word_freq.get(word, 0)
                    word_count += 1
            
            # Normalize score by sentence length
            if word_count > 0:
                score = score / word_count
            
            sentence_scores.append((sentence, score))
        
        return sentence_scores
    
    def summarize(self, text: str, max_length: Optional[int] = None, 
                 num_sentences: Optional[int] = None, **kwargs) -> Dict[str, Union[str, int, float]]:
        """
        Create extractive summary by selecting top-scoring sentences.
        
        Args:
            text (str): Text to summarize
            max_length (int, optional): Maximum character length of summary
            num_sentences (int, optional): Number of sentences to include
            **kwargs: Additional parameters
            
        Returns:
            Dict: Summary results
        """
        try:
            # Clean text
            text = self._clean_text(text)
            
            # Split into sentences
            sentences = sent_tokenize(text)
            
            if len(sentences) <= 3:
                # Too short to summarize meaningfully
                return {
                    'summary': text,
                    'summary_length': len(text),
                    'word_count': len(text.split()),
                    'original_length': len(text),
                    'compression_ratio': 1.0,
                    'method': 'extractive',
                    'sentences_selected': len(sentences),
                    'total_sentences': len(sentences)
                }
            
            # Calculate sentence scores
            sentence_scores = self._calculate_sentence_scores(sentences)
            
            # Sort by score (descending)
            sentence_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Determine number of sentences to select
            if not num_sentences:
                if max_length:
                    # Estimate sentences needed based on average sentence length
                    avg_sentence_length = sum(len(s) for s, _ in sentence_scores) / len(sentence_scores)
                    num_sentences = max(1, int(max_length / avg_sentence_length))
                else:
                    # Default to about 30% of sentences, minimum 3, maximum 10
                    num_sentences = max(3, min(10, len(sentences) // 3))
            
            # Select top sentences
            selected_sentences = [s for s, _ in sentence_scores[:num_sentences]]
            
            # Reorder sentences to maintain original order
            summary_sentences = []
            for sentence in sentences:
                if sentence in selected_sentences:
                    summary_sentences.append(sentence)
            
            summary_text = ' '.join(summary_sentences)
            
            # Trim if exceeds max_length
            if max_length and len(summary_text) > max_length:
                summary_text = summary_text[:max_length].rsplit(' ', 1)[0] + '...'
            
            return {
                'summary': summary_text,
                'summary_length': len(summary_text),
                'word_count': len(summary_text.split()),
                'original_length': len(text),
                'compression_ratio': len(text) / len(summary_text) if len(summary_text) > 0 else 0,
                'method': 'extractive',
                'sentences_selected': len(summary_sentences),
                'total_sentences': len(sentences)
            }
            
        except Exception as e:
            logger.error(f"Error in extractive summarization: {str(e)}")
            raise


class HuggingFaceSummarizer(BaseSummarizer):
    """Hugging Face transformer-based summarizer."""
    
    def __init__(self, model_name: str = "facebook/bart-large-cnn"):
        """
        Initialize Hugging Face summarizer.
        
        Args:
            model_name (str): Hugging Face model name
        """
        try:
            from transformers import pipeline
            self.summarizer = pipeline("summarization", model=model_name)
            self.model_name = model_name
        except ImportError:
            raise ImportError("Transformers library not installed. Run: pip install transformers torch")
        except Exception as e:
            logger.error(f"Error loading Hugging Face model: {str(e)}")
            raise
    
    def summarize(self, text: str, max_length: Optional[int] = None, 
                 min_length: Optional[int] = None, **kwargs) -> Dict[str, Union[str, int, float]]:
        """
        Summarize text using Hugging Face transformers.
        
        Args:
            text (str): Text to summarize
            max_length (int, optional): Maximum length of summary
            min_length (int, optional): Minimum length of summary
            **kwargs: Additional parameters
            
        Returns:
            Dict: Summary results
        """
        try:
            # Set default lengths if not provided
            if max_length is None:
                max_length = min(150, len(text.split()) // 3)
            if min_length is None:
                min_length = max(30, max_length // 4)
            
            # Ensure min_length < max_length
            min_length = min(min_length, max_length - 10)
            
            # Chunk text if too long (BART has 1024 token limit)
            max_chunk_length = 800  # Conservative estimate in words
            words = text.split()
            
            if len(words) <= max_chunk_length:
                chunks = [text]
            else:
                chunks = []
                for i in range(0, len(words), max_chunk_length):
                    chunk = ' '.join(words[i:i + max_chunk_length])
                    chunks.append(chunk)
            
            # Summarize each chunk
            summaries = []
            for chunk in chunks:
                try:
                    result = self.summarizer(
                        chunk,
                        max_length=max_length // len(chunks) if len(chunks) > 1 else max_length,
                        min_length=min_length // len(chunks) if len(chunks) > 1 else min_length,
                        do_sample=False
                    )
                    summaries.append(result[0]['summary_text'])
                except Exception as e:
                    logger.warning(f"Error summarizing chunk: {str(e)}")
                    continue
            
            # Combine summaries
            if len(summaries) > 1:
                # If multiple chunks, summarize the combined summaries
                combined_summary = ' '.join(summaries)
                if len(combined_summary.split()) > max_length:
                    final_result = self.summarizer(
                        combined_summary,
                        max_length=max_length,
                        min_length=min_length,
                        do_sample=False
                    )
                    summary_text = final_result[0]['summary_text']
                else:
                    summary_text = combined_summary
            else:
                summary_text = summaries[0] if summaries else "Unable to generate summary."
            
            return {
                'summary': summary_text,
                'summary_length': len(summary_text),
                'word_count': len(summary_text.split()),
                'original_length': len(text),
                'compression_ratio': len(text) / len(summary_text) if len(summary_text) > 0 else 0,
                'model_used': self.model_name,
                'chunks_processed': len(chunks)
            }
            
        except Exception as e:
            logger.error(f"Error in Hugging Face summarization: {str(e)}")
            raise


class SummarizerFactory:
    """Factory class to create appropriate summarizer instances."""
    
    @staticmethod
    def create_summarizer(summarizer_type: str, **kwargs) -> BaseSummarizer:
        """
        Create a summarizer instance.
        
        Args:
            summarizer_type (str): Type of summarizer ('openai', 'azure-openai', 'extractive', 'huggingface')
            **kwargs: Additional parameters for summarizer initialization
            
        Returns:
            BaseSummarizer: Summarizer instance
        """
        if summarizer_type.lower() in ['openai', 'azure-openai']:
            return OpenAISummarizer(**kwargs)
        elif summarizer_type.lower() == 'extractive':
            return ExtractiveSummarizer(**kwargs)
        elif summarizer_type.lower() == 'huggingface':
            return HuggingFaceSummarizer(**kwargs)
        else:
            raise ValueError(f"Unknown summarizer type: {summarizer_type}")


# Example usage function
def main():
    """Example usage of the summarization module."""
    # Sample text for testing
    sample_text = """
    This is a sample YouTube video transcript about machine learning. Machine learning is a subset of artificial intelligence 
    that enables computers to learn and make decisions from data without being explicitly programmed. There are three main types 
    of machine learning: supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled 
    data to train models that can make predictions on new, unseen data. Common supervised learning algorithms include linear 
    regression, decision trees, and neural networks. Unsupervised learning finds patterns in data without labeled examples. 
    Clustering and dimensionality reduction are common unsupervised learning techniques. Reinforcement learning involves training 
    agents to make decisions in an environment to maximize rewards. This type of learning is commonly used in game playing and 
    robotics applications. Machine learning has revolutionized many industries including healthcare, finance, transportation, 
    and entertainment. As we continue to generate more data, machine learning algorithms become more powerful and accurate.
    """
    
    print("Testing different summarization methods:")
    print("=" * 50)
    
    # Test extractive summarizer
    print("\n1. Extractive Summarizer:")
    try:
        extractive = SummarizerFactory.create_summarizer('extractive')
        result = extractive.summarize(sample_text, num_sentences=3)
        print(f"Summary: {result['summary']}")
        print(f"Compression ratio: {result['compression_ratio']:.2f}")
        print(f"Sentences selected: {result['sentences_selected']}/{result['total_sentences']}")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test Hugging Face summarizer (if available)
    print("\n2. Hugging Face Summarizer:")
    try:
        hf_summarizer = SummarizerFactory.create_summarizer('huggingface')
        result = hf_summarizer.summarize(sample_text, max_length=100)
        print(f"Summary: {result['summary']}")
        print(f"Compression ratio: {result['compression_ratio']:.2f}")
        print(f"Model used: {result['model_used']}")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test OpenAI summarizer (if API key available)
    print("\n3. OpenAI Summarizer:")
    try:
        openai_summarizer = SummarizerFactory.create_summarizer('openai')
        result = openai_summarizer.summarize(sample_text, summary_type='brief')
        print(f"Summary: {result['summary']}")
        print(f"Compression ratio: {result['compression_ratio']:.2f}")
        print(f"Tokens used: {result.get('tokens_used', 'N/A')}")
    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()