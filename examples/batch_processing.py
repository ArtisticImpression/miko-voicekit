"""
Batch processing example for Miko VoiceKit.

This script demonstrates how to process multiple audio files
and generate a summary report.
"""

from miko_voicekit import VoiceKitPipeline
from miko_voicekit.utils.output_formatter import save_output, merge_outputs
from pathlib import Path
import json


def main():
    # Directory containing audio files
    audio_dir = Path("examples/sample_audio")
    output_dir = Path("batch_results")
    
    # Create output directory
    output_dir.mkdir(exist_ok=True)
    
    # Find all audio files
    audio_files = list(audio_dir.glob("*.wav")) + list(audio_dir.glob("*.mp3"))
    
    if not audio_files:
        print(f"No audio files found in {audio_dir}")
        return
    
    print(f"Found {len(audio_files)} audio files to process\n")
    
    # Create pipeline
    pipeline = VoiceKitPipeline({
        'target_sr': 16000,
        'enable_emotion': True,
        'use_pretrained_emotion': False
    })
    
    # Process each file
    results = []
    for i, audio_file in enumerate(audio_files, 1):
        print(f"[{i}/{len(audio_files)}] Processing: {audio_file.name}")
        
        try:
            result = pipeline.process(str(audio_file))
            
            # Save individual result
            output_file = output_dir / f"{audio_file.stem}_result.json"
            save_output(result, str(output_file))
            
            results.append(result)
            print(f"  ✓ Saved to: {output_file.name}")
            print(f"  Duration: {result['file_info']['processed_duration_sec']:.2f}s")
            print(f"  Speakers: {result['analysis']['speaker_count']['estimate']}")
            if result['analysis']['emotion']:
                print(f"  Emotion: {result['analysis']['emotion']['dominant']}")
            print()
            
        except Exception as e:
            print(f"  ✗ Error: {e}\n")
    
    # Create batch summary
    if results:
        summary = merge_outputs(results)
        summary_file = output_dir / "batch_summary.json"
        save_output(summary, str(summary_file))
        
        print("="*60)
        print("BATCH PROCESSING SUMMARY")
        print("="*60)
        print(f"Total files processed: {summary['summary']['total_files']}")
        print(f"Total duration: {summary['summary']['total_duration_sec']:.2f}s")
        print(f"Summary saved to: {summary_file}")
        
        # Calculate statistics
        speaker_counts = [r['analysis']['speaker_count']['estimate'] for r in results]
        avg_speakers = sum(speaker_counts) / len(speaker_counts)
        print(f"Average speakers per file: {avg_speakers:.1f}")
        
        if results[0]['analysis']['emotion']:
            emotions = [r['analysis']['emotion']['dominant'] for r in results]
            emotion_counts = {}
            for emotion in emotions:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
            print("\nEmotion distribution:")
            for emotion, count in sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / len(emotions)) * 100
                print(f"  {emotion}: {count} ({percentage:.1f}%)")


if __name__ == "__main__":
    main()
