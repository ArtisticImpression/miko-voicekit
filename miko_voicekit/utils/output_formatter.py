"""JSON output formatting utilities."""

import json
from datetime import datetime
from typing import Any


def format_output(results: dict, pretty: bool = True) -> str:
    """
    Format processing results as JSON string.
    
    Args:
        results: Results dictionary from pipeline
        pretty: Whether to pretty-print JSON
        
    Returns:
        JSON string
    """
    if pretty:
        return json.dumps(results, indent=2, ensure_ascii=False)
    else:
        return json.dumps(results, ensure_ascii=False)


def create_output_structure(
    file_info: dict,
    preprocessing: dict,
    analysis: dict,
    processing_time: float,
    voicekit_version: str = "0.1.0"
) -> dict:
    """
    Create standardized output structure.
    
    Args:
        file_info: File metadata
        preprocessing: Preprocessing results
        analysis: Analysis results
        processing_time: Total processing time in seconds
        voicekit_version: Version of voicekit
        
    Returns:
        Structured output dictionary
    """
    return {
        "file_info": file_info,
        "preprocessing": preprocessing,
        "analysis": analysis,
        "metadata": {
            "processing_time_sec": round(processing_time, 3),
            "timestamp": datetime.now().isoformat(),
            "voicekit_version": voicekit_version
        }
    }


def save_output(results: dict, output_path: str, pretty: bool = True) -> None:
    """
    Save results to JSON file.
    
    Args:
        results: Results dictionary
        output_path: Path to output file
        pretty: Whether to pretty-print JSON
    """
    json_str = format_output(results, pretty=pretty)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(json_str)


def load_output(input_path: str) -> dict:
    """
    Load results from JSON file.
    
    Args:
        input_path: Path to input JSON file
        
    Returns:
        Results dictionary
    """
    with open(input_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def merge_outputs(outputs: list[dict]) -> dict:
    """
    Merge multiple output dictionaries (for batch processing).
    
    Args:
        outputs: List of output dictionaries
        
    Returns:
        Merged dictionary with all results
    """
    return {
        "batch_results": outputs,
        "summary": {
            "total_files": len(outputs),
            "total_duration_sec": sum(
                o.get("file_info", {}).get("processed_duration_sec", 0)
                for o in outputs
            ),
            "timestamp": datetime.now().isoformat()
        }
    }
