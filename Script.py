import requests
import os
import hashlib
from urllib.parse import urlparse, unquote
from pathlib import Path


def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    print('"I am because we are" - Connecting through shared resources\n')

    # Get URL from user
    url = input("Please enter the image URL: ").strip()

    # Handle multiple URLs if provided (comma-separated)
    urls = [u.strip() for u in url.split(",")] if "," in url else [url]

    successful_downloads = 0

    for current_url in urls:
        if not current_url:
            print("Skipping empty URL...")
            continue

        print(f"\nProcessing: {current_url}")

        try:
            # Create directory if it doesn't exist
            os.makedirs("Fetched_Images", exist_ok=True)

            # Set a respectful user-agent header
            headers = {
                "User-Agent": "UbuntuImageFetcher/1.0 (Community Image Collection Tool)"
            }

            # Fetch the image with timeout and headers
            response = requests.get(
                current_url, headers=headers, timeout=10, stream=True
            )
            response.raise_for_status()  # Raise exception for bad status codes

            # Check important HTTP headers before proceeding
            content_type = response.headers.get("content-type", "")
            content_length = response.headers.get("content-length")

            # Security precaution: Only download image files
            if not content_type.startswith("image/"):
                print(
                    f"✗ Security precaution: URL does not point to an image (Content-Type: {content_type})"
                )
                continue

            # Security precaution: Warn about large files
            if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
                print("⚠ Warning: This is a large file (>10MB).")
                proceed = input("Do you want to continue? (y/N): ").lower()
                if proceed != "y":
                    print("Download cancelled.")
                    continue

            # Extract filename from URL or generate one
            parsed_url = urlparse(current_url)
            filename = unquote(os.path.basename(parsed_url.path))

            if not filename:
                # Generate a filename based on URL and content type
                extension = content_type.split("/")[-1]
                if extension == "jpeg":
                    extension = "jpg"
                filename = f"downloaded_image_{hashlib.md5(current_url.encode()).hexdigest()[:8]}.{extension}"
            else:
                # Ensure the filename has an appropriate extension
                name, ext = os.path.splitext(filename)
                if not ext:
                    extension = content_type.split("/")[-1]
                    if extension == "jpeg":
                        extension = "jpg"
                    filename = f"{filename}.{extension}"

            # Create the full filepath
            filepath = os.path.join("Fetched_Images", filename)

            # Check for duplicate images by content hash
            if check_duplicate_image(response.content):
                print(f"✓ Image already exists in collection (duplicate content)")
                successful_downloads += 1
                continue

            # Check if file with same name exists
            if os.path.exists(filepath):
                print(f"⚠ File {filename} already exists.")
                overwrite = input("Overwrite? (y/N): ").lower()
                if overwrite != "y":
                    # Generate a new filename
                    name, ext = os.path.splitext(filename)
                    counter = 1
                    while os.path.exists(
                        os.path.join("Fetched_Images", f"{name}_{counter}{ext}")
                    ):
                        counter += 1
                    filename = f"{name}_{counter}{ext}"
                    filepath = os.path.join("Fetched_Images", filename)

            # Save the image in binary mode
            with open(filepath, "wb") as f:
                # Write in chunks to handle large files
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            successful_downloads += 1

        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")
        except Exception as e:
            print(f"✗ An error occurred: {e}")

    # Ubuntu-inspired closing message
    if successful_downloads > 0:
        print(
            f"\nConnection strengthened. Community enriched. ({successful_downloads} images added to collection)"
        )
    else:
        print("\nNo images were downloaded, but our community remains strong.")


def check_duplicate_image(content):
    """Check if an image with the same content already exists in the collection"""
    # Create a hash of the image content
    content_hash = hashlib.md5(content).hexdigest()

    # Check if we already have this image in our collection
    if os.path.exists("Fetched_Images"):
        for filename in os.listdir("Fetched_Images"):
            filepath = os.path.join("Fetched_Images", filename)
            if os.path.isfile(filepath):
                try:
                    with open(filepath, "rb") as f:
                        existing_hash = hashlib.md5(f.read()).hexdigest()
                        if existing_hash == content_hash:
                            return True
                except:
                    # Skip files that can't be read
                    continue
    return False


if __name__ == "__main__":
    main()
