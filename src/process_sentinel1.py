import rasterio
import numpy as np
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load Sentinel-1 data
try:
    with rasterio.open("data/raw/home_sentinel2_rgb.tiff") as src:
        logger.info(f"Opened TIFF file with {src.count} bands")
        logger.info(f"Data type: {src.dtypes[0]}")
        vv = src.read(1)  # VV polarization
        vh = src.read(2)  # VH polarization
except Exception as e:
    logger.error(f"Failed to open TIFF file: {e}")
    raise

# Convert to float32 if needed
if vv.dtype != np.float32:
    logger.warning(f"VV band dtype is {vv.dtype}, converting to float32")
    vv = vv.astype(np.float32)
if vh.dtype != np.float32:
    logger.warning(f"VH band dtype is {vh.dtype}, converting to float32")
    vh = vh.astype(np.float32)

# Convert to decibels (dB)
vv_db = 10 * np.log10(vv + 1e-10)  # Add small value to avoid log(0)

# Apply threshold to detect water
water_threshold = -20  # Adjust based on data (typical range: -25 to -15 dB)
flood_mask = vv_db < water_threshold

# Convert boolean flood mask to uint8
flood_mask = flood_mask.astype(np.uint8)

# Save flood mask
os.makedirs("data/processed", exist_ok=True)
with rasterio.open(
    "data/processed/flood_mask_home.tiff",
    "w",
    driver="GTiff",
    height=flood_mask.shape[0],
    width=flood_mask.shape[1],
    count=1,
    dtype=np.uint8,
    crs=src.crs,
    transform=src.transform,
) as dst:
    dst.write(flood_mask, 1)
logger.info("Flood mask saved to data/processed/flood_mask.tiff")