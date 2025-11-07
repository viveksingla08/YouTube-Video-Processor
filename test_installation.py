#!/usr/bin/env python3
"""
Simple test script to verify the installation and basic functionality
of the YouTube Video Processor.
"""

import sys
import os
from pathlib import Path

# Add modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        from modules.transcript_downloader import TranscriptDownloader
        print("✓ TranscriptDownloader imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import TranscriptDownloader: {e}")
        return False
    
    try:
        from modules.text_summarizer import SummarizerFactory, ExtractiveSummarizer
        print("✓ Text summarizer modules imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import text summarizer: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality with sample text."""
    print("\nTesting basic functionality...")
    
    try:
        from modules.text_summarizer import ExtractiveSummarizer
        
        # Test extractive summarization with sample text
        sample_text = """
        This is a test document for the YouTube Video Processor. The purpose of this test 
        is to verify that the extractive summarization functionality works correctly. 
        Extractive summarization selects the most important sentences from the original text. 
        This method does not require external APIs and works entirely offline. It uses 
        natural language processing techniques to score sentences based on word frequency 
        and importance. The final summary consists of the highest-scoring sentences from 
        the original document.
        """
        
        summarizer = ExtractiveSummarizer()
        result = summarizer.summarize(sample_text, num_sentences=2)
        
        print(f"✓ Extractive summarization working")
        print(f"  Original length: {result['original_length']} characters")
        print(f"  Summary length: {result['summary_length']} characters")
        print(f"  Compression ratio: {result['compression_ratio']:.2f}x")
        print(f"  Sample summary: {result['summary'][:100]}...")
        
        return True
        
    except Exception as e:
        print(f"✗ Basic functionality test failed: {e}")
        return False

def test_dependencies():
    """Test that required dependencies are available."""
    print("\nTesting dependencies...")
    
    required_packages = [
        'youtube_transcript_api',
        'nltk'
    ]
    
    optional_packages = [
        'openai',
        'transformers',
        'torch'
    ]
    
    all_good = True
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ Required package '{package}' available")
        except ImportError:
            print(f"✗ Required package '{package}' missing")
            all_good = False
    
    for package in optional_packages:
        try:
            __import__(package)
            print(f"✓ Optional package '{package}' available")
        except ImportError:
            print(f"⚠ Optional package '{package}' not available")
    
    return all_good

def test_output_directories():
    """Test that output directories can be created."""
    print("\nTesting output directories...")
    
    directories = ['data_output', 'logs']
    
    for dir_name in directories:
        try:
            Path(dir_name).mkdir(exist_ok=True)
            print(f"✓ Directory '{dir_name}' ready")
        except Exception as e:
            print(f"✗ Failed to create directory '{dir_name}': {e}")
            return False
    
    return True

def test_config_file():
    """Test configuration file loading."""
    print("\nTesting configuration...")
    
    config_file = Path('config.json')
    if config_file.exists():
        try:
            import json
            with open(config_file, 'r') as f:
                config = json.load(f)
            print("✓ Configuration file loaded successfully")
            
            # Check for OpenAI key
            if config.get('openai_api_key'):
                if config['openai_api_key'].strip():
                    print("✓ OpenAI API key found in config")
                else:
                    print("⚠ OpenAI API key empty in config")
            else:
                print("⚠ No OpenAI API key in config (OpenAI features will be disabled)")
            
            # Check for Azure OpenAI configuration
            if config.get('azure_openai_api_key') and config.get('azure_openai_endpoint'):
                if config['azure_openai_api_key'].strip() and config['azure_openai_endpoint'].strip():
                    print("✓ Azure OpenAI configuration found in config")
                else:
                    print("⚠ Azure OpenAI configuration incomplete in config")
            else:
                print("⚠ No Azure OpenAI configuration in config (Azure OpenAI features will be disabled)")
            
            return True
            
        except Exception as e:
            print(f"✗ Error loading configuration: {e}")
            return False
    else:
        print("⚠ Configuration file not found (will use defaults)")
        return True

def main():
    """Run all tests."""
    print("YouTube Video Processor - Installation Test")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Dependencies Test", test_dependencies),
        ("Basic Functionality Test", test_basic_functionality),
        ("Output Directories Test", test_output_directories),
        ("Configuration Test", test_config_file)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name}")
        print("-" * len(test_name))
        
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nTests passed: {passed}/{len(tests)}")
    
    if passed == len(tests):
        print("\n✓ All tests passed! The installation appears to be working correctly.")
        print("\nYou can now use the program:")
        print("  python main.py <youtube_url>")
    else:
        print(f"\n⚠ {len(tests) - passed} test(s) failed. Check the output above for details.")
        print("\nYou may need to:")
        print("  pip install -r requirements.txt")
        print("  Check your configuration in config.json")
    
    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)