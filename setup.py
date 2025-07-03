from setuptools import setup, find_packages

setup(
    name="flood_mapping_sentinel1",
    version="0.1",
    packages=find_packages(),
    install_requires=[
        "sentinelhub==3.9.0",
        "geopandas==0.14.0",
        "rasterio==1.3.8",
        "numpy==1.24.3",
        "matplotlib==3.7.2",
        "shapely==2.0.1",
    ],
    author="Bharat",
    description="Flood mapping using Sentinel-1 SAR data",
    license="MIT",
)