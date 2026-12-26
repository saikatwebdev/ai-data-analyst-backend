import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.analysis.eda import run_eda
from app.analysis.validation import validate_dataframe
from app.services.dataset_store import (
    get_dataset,
    get_dataset_filename,
    read_dataframe,
    save_dataset,
)

router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)


@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file provided"
        )
    contents = await file.read()

    try:
        df = read_dataframe(file.filename, contents)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="The file could not be read. Check that it is a valid CSV or Excel file."
        )

    errors = validate_dataframe(df)

    if errors:
        raise HTTPException(
            status_code=400,
            detail=errors
        )

    dataset_id = str(uuid.uuid4())

    # Saved to disk too, so the dataset is still there after a restart.
    save_dataset(dataset_id, df, file.filename, contents)

    eda_result = run_eda(df)

    return {
        "dataset_id": dataset_id,
        "filename": file.filename,
        "analysis": eda_result,
    }


@router.get("/{dataset_id}")
def get_dataset_analysis(dataset_id: str):
    """Return a saved dataset's analysis, so the frontend can reopen it."""
    df = get_dataset(dataset_id)

    if df is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    return {
        "dataset_id": dataset_id,
        "filename": get_dataset_filename(dataset_id),
        "analysis": run_eda(df),
    }
