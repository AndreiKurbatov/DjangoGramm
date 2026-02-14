import pytest
from django.contrib.auth.models import User
from django.urls import reverse


@pytest.mark.django_db
def test_add_tags_to_post_view_requires_login(client):
    url = reverse("tags:add_tags", kwargs={"post_id": 1})
    resp = client.post(url, data={"tags": "django"}, follow=False)

    assert resp.status_code == 302
    assert "login" in resp["Location"].lower()


@pytest.mark.django_db
def test_add_tags_to_post_view_returns_400_when_form_invalid(client, monkeypatch):
    import tags.views as tags_views

    user = User.objects.create_user(username="john", email="john@example.com", password="Test12345!")
    client.force_login(user)

    class FakeInvalidForm:
        def __init__(self, data):
            self.cleaned_data = {}
        def is_valid(self):
            return False

    monkeypatch.setattr(tags_views, "AddTagsForm", FakeInvalidForm)

    called = {"count": 0}

    def fake_add_tags_to_post(*args, **kwargs):
        called["count"] += 1

    monkeypatch.setattr(tags_views, "add_tags_to_post", fake_add_tags_to_post)

    url = reverse("tags:add_tags", kwargs={"post_id": 123})
    resp = client.post(url, data={"tags": ""})

    assert resp.status_code == 400
    assert b"Invalid tags" in resp.content
    assert called["count"] == 0


