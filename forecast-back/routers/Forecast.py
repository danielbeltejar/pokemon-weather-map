import logging
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Query, HTTPException
from fastapi import status
from fastapi.responses import StreamingResponse

forecast_router = APIRouter()
logger = logging.getLogger()
IMAGE_ROOT = Path("images").resolve()
ALLOWED_COUNTRIES = {"spain", "germany", "japan", "unitedstates"}


@forecast_router.get("/forecast", status_code=status.HTTP_200_OK)
async def get_forecast(date: str = Query(default=datetime.now().strftime("%Y/%m/%d")),
                       country: str = Query(default="spain")):
    try:
        if country not in ALLOWED_COUNTRIES:
            raise HTTPException(status_code=400, detail="Invalid country")
        parsed_date = datetime.strptime(date, "%Y/%m/%d")
        dir_path = (IMAGE_ROOT / country / parsed_date.strftime("%Y") /
                    parsed_date.strftime("%m") / parsed_date.strftime("%d")).resolve()
        if IMAGE_ROOT not in dir_path.parents:
            raise HTTPException(status_code=400, detail="Invalid forecast path")

        # Check if directory exists
        if not os.path.isdir(dir_path):
            raise HTTPException(status_code=404, detail="Image directory not found for the specified date and country")

        # List files in the directory
        files_in_dir = sorted(p for p in dir_path.iterdir() if p.is_file() and p.suffix.lower() == ".webp")

        # Check if there are files in the directory
        if not files_in_dir:
            raise HTTPException(status_code=404, detail="No image files found for the specified date and country")

        # Get the first file in the directory
        image_path = files_in_dir[0]

        # Return the image as a streaming response
        return StreamingResponse(open(image_path, 'rb'), media_type='image/webp')
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Please use YYYY/MM/DD.")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="An error occurred while processing the request")
