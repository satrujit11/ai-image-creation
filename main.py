from dotenv import load_dotenv
from orchestration import DreamBoardService
import os
import boto3
import json
from enum import Enum
from fastapi import FastAPI
from pydantic import BaseModel
import asyncio

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

s3Client = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION", "ap-south-1")  # default region
)

bucket_name = os.getenv("S3_BUCKET_NAME", "hive-dream-board")

# 1️⃣ Create bucket (skip if it exists)
try:
    s3Client.create_bucket(
        Bucket=bucket_name,
        CreateBucketConfiguration={'LocationConstraint': 'ap-south-1'}
    )
except s3Client.exceptions.BucketAlreadyOwnedByYou:
    pass
except s3Client.exceptions.BucketAlreadyExists:
    raise Exception("Bucket name already taken globally, choose another name")

# 2️⃣ Disable Block Public Access
s3Client.put_public_access_block(
    Bucket=bucket_name,
    PublicAccessBlockConfiguration={
        'BlockPublicAcls': False,
        'IgnorePublicAcls': False,
        'BlockPublicPolicy': False,
        'RestrictPublicBuckets': False
    }
)

# 3️⃣ Add bucket policy for public read
public_policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Sid": "PublicReadGetObject",
        "Effect": "Allow",
        "Principal": "*",
        "Action": ["s3:GetObject"],
        "Resource": [f"arn:aws:s3:::{bucket_name}/*"]
    }]
}

s3Client.put_bucket_policy(
    Bucket=bucket_name,
    Policy=json.dumps(public_policy)
)

print(f"✅ Bucket '{bucket_name}' created and fully public")

service = DreamBoardService(API_KEY, bucket_name, s3_client=s3Client)

app = FastAPI()


class GenderEnum(str, Enum):
    male = "male"
    female = "female"


class ProfessionEnum(str, Enum):
    footballer = "footballer"
    actor = "actor"
    pilot = "pilot"
    police = "police"


class CreateDreamBoard(BaseModel):
    person_url: str
    name: str
    gender: GenderEnum
    profession: ProfessionEnum


@app.post("/generate-image")
async def create_dream_board(dream_board: CreateDreamBoard):
    try:
        # Run the synchronous create_dream_board in a separate thread
        url = await asyncio.to_thread(
            service.create_dream_board,
            person_url=dream_board.person_url,
            name=dream_board.name,
            gender=dream_board.gender,
            profession=dream_board.profession
        )
        if url:
            return {"message": "Dream board created successfully", "url": url}
        else:
            return {"message": "❌ Failed to create dream board"}
    except Exception as e:
        return {"message": f"❌ Error: {e}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
