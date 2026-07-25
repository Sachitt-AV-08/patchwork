from setuptools import setup, find_packages

setup(
    name="patchwork",
    version="1.0.0",
    description="Config file patcher — set/get/diff across YAML, JSON, TOML from one CLI",
    author="A.V. Sachitt",
    url="https://github.com/Sachitt-AV-08/patchwork",
    packages=find_packages(),
    entry_points={"console_scripts": ["patchwork=patchwork.cli:main"]},
    python_requires=">=3.10",
    install_requires=[],
    extras_require={
        "yaml": ["pyyaml"],
        "toml": ["tomli; python_version<'3.11'", "tomli-w"],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Software Development :: Configuration Management",
    ],
)
