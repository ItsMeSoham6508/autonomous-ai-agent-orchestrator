from datetime import datetime
from http import HTTPStatus
import shutil
from typing import List

from fastapi import FastAPI, HTTPException, UploadFile, File
from pathlib import Path
from uuid import uuid4

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

def setup_upload_endpoints(app: FastAPI) -> FastAPI:

    base: str = "/upload"

    @app.post(f"{base}/single")
    async def upload_single_file(file: UploadFile = File(...)):
        if file.filename == "":
            raise HTTPException(status_code=400, detail="No file given")

        
        unique_name: str = str(uuid4()) + Path(file.filename).suffix
        file_path: Path = UPLOAD_DIR / unique_name

        with open(file=file_path, mode='wb') as f:
            shutil.copyfileobj(file.file, f)

        return {
            "filename": file.filename,
            "content_type": file.content_type,
            "size": file.size,
            "location": str(file_path)
        }

    @app.post(f"{base}/multiple")
    async def upload_multiple_files(files: List[UploadFile] = File(...)):

        results = []

        for file in files:
            if file.filename == "":
                raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail="1 or more files is empty")

            unique_name: str = str(uuid4()) + Path(file.filename).suffix
            file_path: Path = UPLOAD_DIR / unique_name

            try:

                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)

                results.append({
                    "filename": file.filename,
                    "stored_filename": file_path,
                    "success": True,
                    "location": str(file_path)
                })

            except Exception as e:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "errors": [f"Failed to save: {str(e)}"]
                })

        successful = [r for r in results if r["success"]]
        failed = [r for r in results if not r["success"]]

        return {
            "total_files": len(files),
            "successful": len(successful),
            "failed": len(failed),
            "upload_time": datetime.now().isoformat(),
            "results": results
        }
        
    return app

        