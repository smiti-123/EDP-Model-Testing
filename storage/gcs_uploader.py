from google import cloud

def upload_fil(local_path, bucket_name, dest_path):
    client = cloud.storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(dest_path)
    blob.upload_from_filename(local_path)
    return f"gs://{bucket_name}/{dest_path}"
