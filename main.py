import replicate
from dotenv import load_dotenv
import os
import boto3
import uuid
from botocore.exceptions import ClientError
# from dotenv import load_dotenv
from typing import List

# Load environment variables (works with .env files, Render, and other platforms)
try:
    load_dotenv(dotenv_path=".env", override=False)  # Don't override existing env vars
except:
    pass  # Ignore if .env file doesn't exist (for cloud platforms)

# Get environment variables with error checking
REPLICATE_API_TOKEN = os.getenv('REPLICATE_API_TOKEN')
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')  # Default region
S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'warner-ai-images')

# Validate critical environment variables
if not REPLICATE_API_TOKEN:
    print("Warning: REPLICATE_API_TOKEN not found in environment variables")

# Initialize Replicate client
try:
    client = replicate.Client(api_token=REPLICATE_API_TOKEN) if REPLICATE_API_TOKEN else None
except Exception as e:
    print(f"Error initializing Replicate client: {e}")
    client = None

# AWS S3 Configuration
# You'll need to set these environment variables or replace with your values


def upload_image_url_to_s3(image_url: str, filename_prefix: str = "generated") -> str:
    """
    Download an image from URL and upload to S3

    Args:
        image_url: URL of the image to download and upload
        filename_prefix: Prefix for the S3 filename

    Returns:
        Public S3 URL of the uploaded image, or None if upload fails
    """
    try:
        import requests

        # Download image from URL
        response = requests.get(image_url)
        response.raise_for_status()

        # Generate unique filename
        unique_filename = f"{filename_prefix}_images/{uuid.uuid4()}.jpg"

        # Initialize S3 client
        s3_client = boto3.client(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION
        )

        # Upload to S3
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=unique_filename,
            Body=response.content,
            ACL='public-read',
            ContentType='image/jpeg'
        )

        # Generate public URL
        public_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{unique_filename}"
        print(f"Successfully uploaded image to S3: {public_url}")
        return public_url

    except Exception as e:
        print(f"Error uploading image URL to S3: {e}")
        return None

def upload_image_to_s3(file_path: str) -> str:
    """
    Upload an image file to AWS S3 and return the public URL

    Args:
        file_path: Local path to the image file

    Returns:
        Public URL of the uploaded image, or None if upload fails
    """
    try:
        # Initialize S3 client
        s3_client = boto3.client(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION
        )

        # Generate unique filename
        file_extension = os.path.splitext(file_path)[1]
        unique_filename = f"reference_images/{uuid.uuid4()}{file_extension}"

        # Upload file to S3
        with open(file_path, 'rb') as file:
            s3_client.upload_fileobj(
                file,
                S3_BUCKET_NAME,
                unique_filename,
                ExtraArgs={
                    'ACL': 'public-read',  # Make the file publicly accessible
                    'ContentType': f'image/{file_extension[1:]}'  # Set appropriate content type
                }
            )

        # Generate public URL
        public_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{unique_filename}"
        print(f"Successfully uploaded to S3: {public_url}")
        return public_url

    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        return None
    except ClientError as e:
        print(f"AWS S3 Error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error uploading {file_path}: {e}")
        return None

def delete_s3_images(s3_urls: List[str]) -> None:
    """
    Delete multiple images from S3 bucket

    Args:
        s3_urls: List of S3 URLs to delete
    """
    if not s3_urls:
        return

    try:
        # Initialize S3 client
        s3_client = boto3.client(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION
        )

        # Extract S3 keys from URLs and delete
        for url in s3_urls:
            try:
                # Extract the S3 key from the URL
                # URL format: https://bucket-name.s3.region.amazonaws.com/key
                if S3_BUCKET_NAME in url and 'amazonaws.com' in url:
                    # Split URL to get the key part
                    key = url.split(f"{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/")[1]

                    # Delete the object
                    s3_client.delete_object(Bucket=S3_BUCKET_NAME, Key=key)
                    print(f"Successfully deleted S3 image: {key}")
                else:
                    print(f"Invalid S3 URL format: {url}")

            except IndexError:
                print(f"Failed to extract S3 key from URL: {url}")
            except ClientError as e:
                print(f"Failed to delete S3 object {url}: {e}")
            except Exception as e:
                print(f"Unexpected error deleting {url}: {e}")

    except Exception as e:
        print(f"Error initializing S3 client for deletion: {e}")
def enhanceImage(imageUrl:str):
    """
    A function to enhance images, blurred or ai generated images
    """
    input = {
        "image": imageUrl,
        "codeformer_fidelity": 0.5
    }

    output = client.run(
        "sczhou/codeformer:cc4956dd26fa5a7185d5660cc9100fab1b8070a1d1654a8bb5eb6d443b020bb2",
        input=input,
    )

    # To access the file URL:
    print(type(output))
    #=> "https://replicate.delivery/.../output.png"

    # To write the file to disk:
    # with open("output.png", "wb") as file:
    #     file.write(output.read())
    #=> output.png written to disk
    return output



def generateImage(prompt:str,res:str, aspectRatio:str,tags:List[str],refImages:List[str]):
    # Print arguments for debugging
    print("=== generateImage Arguments ===")
    print(f"prompt: {prompt}")
    print(f"res: {res}")
    print(f"aspectRatio: {aspectRatio}")
    print(f"tags: {tags}")
    print(f"refImages: {refImages}")
    print("==============================")
    imagesList = []
    for img in refImages:
        # Remove 'file://' prefix if present
        if img.startswith('file://'):
            img_path = img[7:]  # Remove 'file://' prefix
        else:
            img_path = img

        # Upload image to S3 and get public URL
        try:
            public_url = upload_image_to_s3(img_path)
            if public_url:
                imagesList.append(public_url)
                print(f"Successfully uploaded and added image: {public_url}")
            else:
                print(f"Failed to upload image: {img_path}")
        except Exception as e:
            print(f"Failed to process image {img_path}: {e}")
            continue
    try:
        output = client.run(
        "runwayml/gen4-image",
         input={
            "prompt": prompt,
            "resolution": res,
            "aspect_ratio": aspectRatio,
            "reference_tags": tags,
            "reference_images": imagesList
        }
        )

        # To access the file URL:
        print(f"Generated image output: {output}")
        print(f"Generated image output type: {type(output)}")

        # Extract URL from FileOutput if needed
        if hasattr(output, 'url'):
            image_url = output.url
        elif hasattr(output, '__str__'):
            image_url = str(output)
        else:
            image_url = output

        print(f"Extracted image URL: {image_url}")

        # Upload generated image to S3 for stable URL
        print("Uploading generated image to S3...")
        s3_image_url = upload_image_url_to_s3(image_url, "generated")

        if not s3_image_url:
            print("Failed to upload to S3, using original URL for enhancement")
            s3_image_url = image_url

        # Enhance the generated image using S3 URL
        print("Enhancing generated image...")
        enhanced_output = enhanceImage(s3_image_url)
        print(f"Enhanced image output: {enhanced_output}")

        # Clean up the generated image from S3 (keep only the enhanced version)
        if s3_image_url != image_url:  # Only delete if we uploaded to S3
            print("Cleaning up generated image from S3...")
            delete_s3_images([s3_image_url])

        return enhanced_output

    except Exception as e:
        print(f"Error generating image: {e}")
        return None

    finally:
        # Clean up: Delete uploaded S3 images after generation
        if imagesList:
            print(f"Cleaning up {len(imagesList)} uploaded reference images...")
            delete_s3_images(imagesList)


def run(prompt: str, res: str, aspectRatio: str, tags: List[str], refImages: List[str]):
    """
    Generate an image then enhance it
    """
    # First generate the image
    generated_image_url = generateImage(prompt, res, aspectRatio, tags, refImages)
    
    # Then enhance the generated image
    enhanced_image_url = enhanceImage(generated_image_url)
    
    return {
        "generated_image": generated_image_url,
        "enhanced_image": enhanced_image_url
    }

if __name__ == "__main__":
    val = generateImage("an astrounot on mars","1080p", "4:3",[],[])
    print(val)