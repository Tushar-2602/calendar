import os
import boto3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from botocore.exceptions import ClientError

app = FastAPI()

S3_BUCKET = os.environ.get("S3_name", "myuser")
S3_REGION = os.environ.get("S3_region", "myuser")
AWS_ACCESS_KEY_ID = os.environ.get("S3_access_key", "myuser")
AWS_SECRET_ACCESS_KEY = os.environ.get("S3_secret_key", "myuser")
continued=1

s3_client = boto3.client(
    "s3",
    region_name=S3_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
)


class ChunkUploadRequest(BaseModel):
    uploadId: str = Field(min_length=1, max_length=200)
    segmentIndex: int = Field(ge=0)
    chunkIndex: int = Field(ge=0)
    totalChunks: int = Field(gt=0)
    salt: str = Field(min_length=1)
    iv: str = Field(min_length=1)


@app.post("/api/height324/gets3url")
def generate_upload_url(request: ChunkUploadRequest):
    if request.chunkIndex >= request.totalChunks:
        raise HTTPException(
            status_code=400,
            detail="chunkIndex must be less than totalChunks",
        )

    # Example: uploads/<uploadId>/segment_0_chunk_0.enc
    filename = (
        f"segment_{request.segmentIndex}_"
        f"chunk_{request.chunkIndex}.enc"
    )
    key = f"uploads/{request.uploadId}/{filename}"

    try:
        signed_url = s3_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": S3_BUCKET,
                "Key": key,
                "ContentType": "application/octet-stream",
            },
            ExpiresIn=3600,
        )

        return {
            "uploadUrl": signed_url,
            "key": key,
            "filename": filename,
            "method": "PUT",
            "expiresIn": 3600,
            "salt": request.salt,
            "iv": request.iv,
            "continued":continued
        }

    except ClientError as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate S3 upload URL",
        ) from e
        
        
@app.get("/api/height324")
def close():
    global continued
    
    if(continued==1):
        continued=0
    else:
        continued=1
        
    return {
        "continued":continued
    }
    
    
@app.get("/api/health")
def ok():
    return {
        "message":"GOOD"
    }