"""Setup configuration for Miko VoiceKit."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read version
version_dict = {}
with open("miko_voicekit/__version__.py") as f:
    exec(f.read(), version_dict)

setup(
    name="miko-voicekit",
    version=version_dict['__version__'],
    author="Artistic Impression",
    author_email="contact@artisticimpression.org",
    description="A modular voice preprocessing toolkit for Miko AI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ArtisticImpression/miko-voicekit",
    packages=find_packages(exclude=["tests", "examples"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio :: Analysis",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "librosa>=0.10.0",
        "soundfile>=0.12.0",
        "scipy>=1.7.0",
        "scikit-learn>=1.0.0",
        "click>=8.0.0",
    ],
    extras_require={
        "emotion": [
            "transformers>=4.30.0",
            "torch>=2.0.0",
        ],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
    },
    entry_points={
        "console_scripts": [
            "miko-voicekit=miko_voicekit.cli.main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
