"""
Basic usage example for Miko VoiceKit.

This script demonstrates how to process a single audio file
using the VoiceKitPipeline.
"""

from miko_voicekit import VoiceKitPipeline
import json


def main():
    # Path to your audio file
    audio_file = "examples/sample_audio/sample1.wav"
    
    # Create pipeline with default configuration
    pipeline = VoiceKitPipeline()
    
    # Or create with custom configuration
    # pipeline = VoiceKitPipeline({
    #     'target_sr': 16000,
    #     'silence_threshold_db': -40,
    #     'noise_reduce_factor': 0.5,
    #     'max_speakers': 5,
    #     'enable_emotion': True,
    #     'use_pretrained_emotion': False  # Set to True to use pretrained model
    # })
    
    print(f"Processing: {audio_file}")
    
    # Process the audio file
    result = pipeline.process(audio_file)
    
    # Print results
    print("\n" + "="*60)
    print("PROCESSING RESULTS")
    print("="*60)
    print(json.dumps(result, indent=2))
    
    # Access specific results
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"File: {result['file_info']['filename']}")
    print(f"Original duration: {result['file_info']['original_duration_sec']:.2f}s")
    print(f"Processed duration: {result['file_info']['processed_duration_sec']:.2f}s")
    print(f"Silence removed: {result['preprocessing']['silence_removed_sec']:.2f}s")
    print(f"Estimated speakers: {result['analysis']['speaker_count']['estimate']}")
    print(f"Speaker confidence: {result['analysis']['speaker_count']['confidence']:.2f}")
    
    if result['analysis']['emotion']:
        print(f"Dominant emotion: {result['analysis']['emotion']['dominant']}")
        print(f"Emotion scores:")
        for emotion, score in result['analysis']['emotion']['scores'].items():
            print(f"  {emotion}: {score:.3f}")
    
    print(f"\nProcessing time: {result['metadata']['processing_time_sec']:.2f}s")
    
    # Save to file
    output_file = "output_result.json"
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
