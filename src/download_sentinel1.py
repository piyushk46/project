from sentinelhub import SHConfig, SentinelHubRequest, DataCollection, BBox, CRS, MimeType
from datetime import datetime
import json
import os
import rasterio
import numpy as np
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
try:
    with open("config/sentinelhub_config.json", "r") as f:
        config_data = json.load(f)
except Exception as e:
    logger.error(f"Failed to load config: {e}")
    raise

config = SHConfig()
config.sh_client_id = config_data["client_id"]
config.sh_client_secret = config_data["client_secret"]

# Define area of interest (Dibrugarh, Assam, India)
coords = (94.85, 27.35, 95.05, 27.55)
bbox = BBox(bbox=coords, crs=CRS.WGS84)

# Define time range (April-June 2025 for recent flood event)
time_interval = ("2025-04-01", "2025-06-30")

# Sentinel-1 request with explicit float32 output
evalscript = """
//VERSION=3
function setup() {
  return {
    input: ["VV", "VH"],
    output: { bands: 2, format: "image/tiff", sampleType: "FLOAT32", noData: 0 }
  };
}
function evaluatePixel(sample) {
  return [sample.VV, sample.VH];
}
"""

try:
    request = SentinelHubRequest(
        evalscript=evalscript,
        input_data=[
            SentinelHubRequest.input_data(
                data_collection=DataCollection.SENTINEL1_IW,
                time_interval=time_interval
            )
        ],
        responses=[SentinelHubRequest.output_response("default", MimeType.TIFF)],
        bbox=bbox,
        size=[512, 512],
        config=config
    )

    # Download data
    logger.info("Downloading Sentinel-1 data...")
    data = request.get_data()[0]
    logger.info(f"Data downloaded, shape: {data.shape}, dtype: {data.dtype}")

    # Validate data
    if data.size < 512 * 512:  # Check if data is too small
        logger.error("Downloaded data is too small, likely no valid Sentinel-1 data available")
        raise ValueError("Invalid data size, check time_interval or coords")
    if data.dtype != np.float32:
        logger.warning(f"Data dtype is {data.dtype}, converting to float32")
        data = data.astype(np.float32)

    # Reshape data to (height, width, bands)
    data_array = data.reshape(512, 512, 2)

    # Save as GeoTIFF
    os.makedirs("data/raw", exist_ok=True)
    output_file = "data/raw/sentinel1_data.tiff"
    with rasterio.open(
        output_file,
        "w",
        driver="GTiff",
        height=data_array.shape[0],
        width=data_array.shape[1],
        count=data_array.shape[2],
        dtype=np.float32,
        crs=CRS.WGS84.pyproj_crs(),
        transform=rasterio.transform.from_bounds(*coords, data_array.shape[1], data_array.shape[0]),
    ) as dst:
        dst.write(data_array.transpose(2, 0, 1))
    logger.info(f"GeoTIFF saved to {output_file}")

except Exception as e:
    logger.error(f"Download failed: {e}")
    raise