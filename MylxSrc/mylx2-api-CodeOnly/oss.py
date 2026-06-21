import os

from PIL import Image

from fastapi import FastAPI
from fastapi.responses import FileResponse
import uvicorn


TMP_DIR="tmp"
OSS_DIR="oss"
OVR_DIR="overlay"
CONFIG_PRD = {
    "name": "墨宇留香后端接口",
    "desc": "",
    "oss": "http://36.50.226.120:10095",
    "cache": 2 * 60 * 60
}
CONFIG_DEV = {
    "name": "墨宇留香后端接口",
    "desc": "",
    "oss": "http://10.0.0.2:32340/",
    "cache": 1
}

from PIL import Image

def convert_to_jpg(input_path, output_path, quality=85):
    """
    Convert an image to JPG format and save it with specified quality.
    
    :param input_path: Path to the input image file.
    :param output_path: Path to save the output JPG file.
    :param quality: Quality of the output JPG file (1-100).
    """
    try:
        # Open the input image
        with Image.open(input_path) as img:
            # Convert to RGB mode if the image has alpha channel (e.g., PNG)
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                img = img.convert("RGB")
            
            # Save the image as JPG with the specified quality
            img.save(output_path, format="JPEG", quality=quality)
            print(f"Image successfully saved as {output_path} with quality {quality}.")
    except Exception as e:
        print(f"Error: {e}")

if os.path.isfile("debug"):
    CONFIG = CONFIG_DEV
else:
    CONFIG = CONFIG_PRD

DEFAULT_CACHE_TIME = CONFIG["cache"]

app = FastAPI()

@app.get("/{file_name:path}")
async def file(file_name: str):
    file_path = f"{OVR_DIR}/{file_name}"
    if os.path.isfile(file_path):
        return FileResponse(file_path, filename=file_name)
    file_path = f"{OSS_DIR}/{file_name}"
    if os.path.isfile(file_path):
        return FileResponse(file_path, filename=file_name)
    raw_file_path = f"{TMP_DIR}/{file_name}"
    print("Trying",raw_file_path)
    if os.path.isfile(raw_file_path):
        convert_to_jpg(raw_file_path,file_path,60)
        return FileResponse(file_path, media_type="image/jpg", filename=file_name)

# Run the app
if __name__ == "__main__":
    uvicorn.run("oss:app", host="0.0.0.0", port=32340, log_level="info")
