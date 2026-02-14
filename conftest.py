import pytest

class FakeStorage:
    def generate_filename(self, filename):
        return filename

    def get_available_name(self, name, max_length=None):
        return name

    def save(self, name, content, max_length=None):
        return name

    def delete(self, name):
        return None

    def exists(self, name):
        return True

    def url(self, name):
        return f"/media/{name}"


@pytest.fixture(autouse=True)
def _patch_cloud_storages(monkeypatch):
    from posts.models import PostImage
    from profiles.models import Profile

    fake = FakeStorage()

    PostImage._meta.get_field("post_image_ref").storage = fake
    Profile._meta.get_field("avatar").storage = fake