#!/usr/bin/env python3
"""
Check what's actually in the GCS bucket to debug the issue.
"""
import os
from dotenv import load_dotenv
from google.cloud import storage

def check_gcs_bucket():
    """Check the contents of the GCS bucket."""
    load_dotenv()
    
    # Set up authentication
    credentials_path = os.getenv('GCS_CREDENTIALS_PATH')
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
    
    project_id = os.getenv('GCP_PROJECT_ID')
    bucket_name = "aiartisans-7-cloud-storage"
    folder_path = "kyc-documents/drive-download-20250808T133605Z-001"
    
    print("GCS BUCKET EXPLORATION")
    print("=" * 50)
    print(f"Project: {project_id}")
    print(f"Bucket: {bucket_name}")
    print(f"Folder: {folder_path}")
    
    try:
        # Initialize client
        client = storage.Client(project=project_id)
        bucket = client.bucket(bucket_name)
        
        print(f"\n1. BUCKET EXISTS CHECK:")
        if bucket.exists():
            print(f"   [SUCCESS] Bucket '{bucket_name}' exists")
        else:
            print(f"   [ERROR] Bucket '{bucket_name}' does not exist")
            return
        
        print(f"\n2. LISTING ALL FILES IN BUCKET:")
        all_blobs = list(bucket.list_blobs())
        print(f"   Total files in bucket: {len(all_blobs)}")
        
        if all_blobs:
            print(f"   First 10 files:")
            for i, blob in enumerate(all_blobs[:10]):
                print(f"     {i+1}. {blob.name} ({blob.size} bytes)")
        
        print(f"\n3. CHECKING SPECIFIC FOLDER:")
        folder_blobs = list(bucket.list_blobs(prefix=folder_path))
        print(f"   Files in '{folder_path}': {len(folder_blobs)}")
        
        if folder_blobs:
            print(f"   Files found:")
            for blob in folder_blobs:
                file_ext = '.' + blob.name.split('.')[-1].lower() if '.' in blob.name else 'no extension'
                print(f"     - {blob.name} ({blob.size} bytes, {file_ext})")
        else:
            print(f"   [WARNING] No files found in this folder")
        
        print(f"\n4. CHECKING ALTERNATIVE PATHS:")
        alt_paths = [
            "kyc-documents/drive-download-20250808T133605Z-001/",  # with trailing slash
            "kyc-documents/",  # parent folder
            "kyc-documents/drive-download-20250808T133605Z-001",   # original
        ]
        
        for alt_path in alt_paths:
            alt_blobs = list(bucket.list_blobs(prefix=alt_path))
            print(f"   '{alt_path}': {len(alt_blobs)} files")
            if alt_blobs and len(alt_blobs) <= 5:
                for blob in alt_blobs:
                    print(f"     - {blob.name}")
        
        print(f"\n5. SUPPORTED FORMATS:")
        supported = ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp']
        print(f"   System supports: {', '.join(supported)}")
        
        # Check for any documents with supported extensions
        print(f"\n6. FINDING DOCUMENTS WITH SUPPORTED EXTENSIONS:")
        found_docs = []
        for blob in all_blobs:
            if any(blob.name.lower().endswith(ext) for ext in supported):
                found_docs.append(blob.name)
        
        if found_docs:
            print(f"   Found {len(found_docs)} supported documents:")
            for doc in found_docs[:10]:  # Show first 10
                print(f"     - {doc}")
            if len(found_docs) > 10:
                print(f"     ... and {len(found_docs) - 10} more")
        else:
            print(f"   [WARNING] No documents with supported extensions found in entire bucket")
        
        # Recommend correct path
        if found_docs:
            print(f"\n7. RECOMMENDED ACTION:")
            # Find the most common directory prefix
            prefixes = {}
            for doc in found_docs:
                parts = doc.split('/')[:-1]  # exclude filename
                if parts:
                    prefix = '/'.join(parts)
                    prefixes[prefix] = prefixes.get(prefix, 0) + 1
            
            if prefixes:
                best_prefix = max(prefixes, key=prefixes.get)
                print(f"   Use this GCS path: gs://{bucket_name}/{best_prefix}/")
                print(f"   Contains {prefixes[best_prefix]} documents")
        
    except Exception as e:
        print(f"[ERROR] Failed to check bucket: {e}")
        print(f"Make sure:")
        print(f"1. Service account has Storage Admin role")
        print(f"2. Bucket name is correct: {bucket_name}")
        print(f"3. Credentials file exists: {credentials_path}")

if __name__ == "__main__":
    check_gcs_bucket()