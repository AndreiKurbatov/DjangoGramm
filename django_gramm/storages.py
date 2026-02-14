from storages.backends.gcloud import GoogleCloudStorage

class PostImagesStorage(GoogleCloudStorage):
    bucket_name = "django-gramm-post-images"

class AvatarsStorage(GoogleCloudStorage):
    bucket_name = "django-gramm-avatars"
