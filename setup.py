"""Setup configuration for loan-eligibility-engine package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="loan-eligibility-engine",
    version="1.0.0",
    author="Pradeep Sharma",
    author_email="pradeep@gradientascent.in",
    description="AI-powered loan eligibility calculator with EMI computation and property matching",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/loan-eligibility-engine",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.11",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "loan-eligibility-engine=app:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    project_urls={
        "Bug Reports": "https://github.com/your-org/loan-eligibility-engine/issues",
        "Source": "https://github.com/your-org/loan-eligibility-engine",
        "Documentation": "https://github.com/your-org/loan-eligibility-engine/blob/main/README.md",
    },
)
