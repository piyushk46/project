import rasterio
import numpy as np
import matplotlib.pyplot as plt
import os
import logging
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load flood mask
try:
    with rasterio.open("data/processed/flood_mask_home.tiff") as src:
        flood_mask = src.read(1)
        transform = src.transform
        logger.info("Flood mask loaded successfully")
except Exception as e:
    logger.error(f"Failed to load flood mask: {e}")
    raise

# Load Sentinel-2 RGB image
try:
    with rasterio.open("data/raw/home_sentinel2_rgb.tiff") as src:
        rgb = src.read([1, 2, 3])  # R, G, B bands
        logger.info("Sentinel-2 RGB loaded successfully")
except Exception as e:
    logger.error(f"Failed to load Sentinel-2 data: {e}")
    raise

# Plot satellite view
plt.figure(figsize=(12, 12))

# Normalize RGB for display
rgb_norm = np.clip(rgb / np.percentile(rgb, 95), 0, 1)
plt.imshow(rgb_norm.transpose(1, 2, 0))  # RGB display

# Overlay flood mask
flood_mask_alpha = np.where(flood_mask == 1, 0.5, 0.0)
plt.imshow(flood_mask, cmap="Blues", alpha=flood_mask_alpha)

# Add location names
plt.text(50, 50, "Moran Dekhari No 1", color="white", fontsize=14, weight="bold", bbox=dict(facecolor="black", alpha=0.5))
plt.text(100, 450, "Aideu Handique Path", color="white", fontsize=12, weight="bold", bbox=dict(facecolor="black", alpha=0.5))

# Add legend
legend_elements = [
    Rectangle((0, 0), 1, 1, facecolor="blue", alpha=0.5, label="Flooded Area"),
    Line2D([0], [0], color="white", lw=0, label="Non-Flooded", marker="s", markersize=10, markerfacecolor="gray")
]
plt.legend(handles=legend_elements, loc="upper right", fontsize=12)

plt.title("Flood Map of Dikhari, Moran (April-June 2025)", fontsize=16)
plt.axis("off")  # Hide axes for cleaner map

# Save as HD PNG
os.makedirs("data/output", exist_ok=True)
plt.savefig("data/output/flood_map_home_rgb.png", format="png", dpi=300, bbox_inches="tight")
plt.close()
logger.info("HD satellite view saved to data/output/flood_map_home_rgb.png")