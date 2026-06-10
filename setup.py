#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse - 中国热点趋势聚合分析工具
Setup configuration
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as f:
    long_description = f.read()

with open(os.path.join(here, "requirements.txt"), "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="chinatrendpulse",
    version="1.0.0",
    author="ChinaTrendPulse Team",
    author_email="",
    description="中国热点趋势聚合分析工具 - 跨平台智能研究引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/blueeagle/ChinaTrendPulse",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "chinatrendpulse=chinatrendpulse.cli:main",
            "ctp=chinatrendpulse.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
