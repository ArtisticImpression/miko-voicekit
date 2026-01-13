"""Command-line interface for Miko VoiceKit."""

import click
import os
import sys
from pathlib import Path

from miko_voicekit.pipeline.processor import VoiceKitPipeline
from miko_voicekit.utils.output_formatter import save_output, merge_outputs
from miko_voicekit.__version__ import __version__


@click.group()
@click.version_option(version=__version__, prog_name="miko-voicekit")
def cli():
    """
    Miko VoiceKit - A modular voice preprocessing toolkit.
    
    Developed by Artistic Impression for Miko AI.
    """
    pass


@cli.command()
@click.argument('audio_file', type=click.Path(exists=True))
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='Output JSON file path (default: print to console)'
)
@click.option(
    '--target-sr',
    type=int,
    default=16000,
    help='Target sample rate in Hz (default: 16000)'
)
@click.option(
    '--silence-threshold',
    type=float,
    default=-40.0,
    help='Silence threshold in dB (default: -40)'
)
@click.option(
    '--noise-factor',
    type=float,
    default=0.5,
    help='Noise reduction factor 0-1 (default: 0.5)'
)
@click.option(
    '--max-speakers',
    type=int,
    default=5,
    help='Maximum number of speakers to detect (default: 5)'
)
@click.option(
    '--no-emotion',
    is_flag=True,
    help='Disable emotion detection'
)
@click.option(
    '--pretrained-emotion',
    is_flag=True,
    help='Use pretrained emotion model (requires transformers)'
)
def process(
    audio_file,
    output,
    target_sr,
    silence_threshold,
    noise_factor,
    max_speakers,
    no_emotion,
    pretrained_emotion
):
    """
    Process a single audio file.
    
    Example:
        miko-voicekit process input.wav --output results.json
    """
    try:
        # Create pipeline
        config = {
            'target_sr': target_sr,
            'silence_threshold_db': silence_threshold,
            'noise_reduce_factor': noise_factor,
            'max_speakers': max_speakers,
            'enable_emotion': not no_emotion,
            'use_pretrained_emotion': pretrained_emotion
        }
        
        pipeline = VoiceKitPipeline(config)
        
        # Process
        click.echo(f"Processing: {audio_file}")
        result = pipeline.process(audio_file)
        
        # Output
        if output:
            save_output(result, output)
            click.echo(f"✓ Results saved to: {output}")
        else:
            import json
            click.echo(json.dumps(result, indent=2))
        
        click.echo(f"✓ Processing completed in {result['metadata']['processing_time_sec']:.2f}s")
        
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('input_dir', type=click.Path(exists=True, file_okay=False))
@click.option(
    '--output-dir', '-o',
    type=click.Path(),
    required=True,
    help='Output directory for JSON files'
)
@click.option(
    '--pattern',
    default='*.wav',
    help='File pattern to match (default: *.wav)'
)
@click.option(
    '--target-sr',
    type=int,
    default=16000,
    help='Target sample rate in Hz (default: 16000)'
)
@click.option(
    '--no-emotion',
    is_flag=True,
    help='Disable emotion detection'
)
def batch(input_dir, output_dir, pattern, target_sr, no_emotion):
    """
    Process multiple audio files in a directory.
    
    Example:
        miko-voicekit batch ./audio_files/ --output-dir ./results/
    """
    try:
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Find audio files
        input_path = Path(input_dir)
        audio_files = list(input_path.glob(pattern))
        
        if not audio_files:
            click.echo(f"✗ No files matching '{pattern}' found in {input_dir}")
            sys.exit(1)
        
        click.echo(f"Found {len(audio_files)} files to process")
        
        # Create pipeline
        config = {
            'target_sr': target_sr,
            'enable_emotion': not no_emotion,
            'use_pretrained_emotion': False
        }
        
        pipeline = VoiceKitPipeline(config)
        
        # Process each file
        results = []
        for i, audio_file in enumerate(audio_files, 1):
            try:
                click.echo(f"[{i}/{len(audio_files)}] Processing: {audio_file.name}")
                result = pipeline.process(str(audio_file))
                
                # Save individual result
                output_file = Path(output_dir) / f"{audio_file.stem}_result.json"
                save_output(result, str(output_file))
                
                results.append(result)
                click.echo(f"  ✓ Saved to: {output_file.name}")
                
            except Exception as e:
                click.echo(f"  ✗ Error: {e}", err=True)
        
        # Save batch summary
        if results:
            summary = merge_outputs(results)
            summary_file = Path(output_dir) / "batch_summary.json"
            save_output(summary, str(summary_file))
            click.echo(f"\n✓ Batch processing complete. Summary saved to: {summary_file}")
        
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def info():
    """Display version and system information."""
    click.echo(f"Miko VoiceKit v{__version__}")
    click.echo("Developed by Artistic Impression")
    click.echo("\nInstalled dependencies:")
    
    try:
        import librosa
        click.echo(f"  ✓ librosa {librosa.__version__}")
    except ImportError:
        click.echo("  ✗ librosa (not installed)")
    
    try:
        import soundfile
        click.echo(f"  ✓ soundfile {soundfile.__version__}")
    except ImportError:
        click.echo("  ✗ soundfile (not installed)")
    
    try:
        import sklearn
        click.echo(f"  ✓ scikit-learn {sklearn.__version__}")
    except ImportError:
        click.echo("  ✗ scikit-learn (not installed)")
    
    try:
        import transformers
        click.echo(f"  ✓ transformers {transformers.__version__}")
    except ImportError:
        click.echo("  ✗ transformers (optional, not installed)")


def main():
    """Entry point for CLI."""
    cli()


if __name__ == '__main__':
    main()
