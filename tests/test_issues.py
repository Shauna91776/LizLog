from website.models import Issue
from io import BytesIO
from PIL import Image
from pathlib import Path

def test_user_can_report_issue(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    response = client.post("/", data={
        "description": "Broken streetlight outside my house.",
        "street": "Main Road",
        "contacts": "Neighbour John"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Issue reported successfully." in response.data
    assert b"Broken streetlight outside my house." in response.data


def test_empty_issue_description_is_rejected(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    response = client.post("/", data={
        "description": "   ",
        "street": "Main Road",
        "contacts": ""
    })

    assert b"Issue description cannot be empty." in response.data


def test_issue_description_over_1000_characters_is_rejected(
    client, create_user
):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    response = client.post("/", data={
        "description": "A" * 1001,
        "street": "Main Road",
        "contacts": ""
    })

    assert b"Issue description is too long." in response.data


def test_user_only_sees_their_own_issues(client, create_user):
    create_user("alice")
    create_user("bob")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    client.post("/", data={
        "description": "Broken streetlight",
        "street": "Main Road",
        "contacts": ""
    })

    client.get("/logout")

    client.post("/login", data={
        "username": "bob",
        "password": "Password123!"
    })

    response = client.get("/")

    assert b"Broken streetlight" not in response.data



def test_user_can_edit_their_own_issue(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    client.post("/", data={
        "description": "Broken streetlight",
        "street": "Main Road",
        "contacts": ""
    })

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    response = client.post(
        f"/issues/{issue_id}/edit",
        data={
            "description": "Streetlight repaired soon",
            "street": "Main Road",
            "contacts": "Neighbour John",
            "status": "In progress"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Issue updated successfully." in response.data
    assert b"Streetlight repaired soon" in response.data
    assert b"In progress" in response.data


def test_user_cannot_edit_another_users_issue(client, create_user):
    create_user("alice")
    create_user("bob")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    client.post("/", data={
        "description": "Broken streetlight",
        "street": "Main Road",
        "contacts": ""
    })

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    client.get("/logout")

    client.post("/login", data={
        "username": "bob",
        "password": "Password123!"
    })

    response = client.get(f"/issues/{issue_id}/edit")

    assert response.status_code == 403



def test_user_can_delete_their_own_issue(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    client.post("/", data={
        "description": "Broken streetlight",
        "street": "Main Road",
        "contacts": ""
    })

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    response = client.post(
        f"/issues/{issue_id}/delete",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Issue deleted successfully." in response.data
    assert Issue.query.count() == 0


def test_user_cannot_delete_another_users_issue(client, create_user):
    create_user("alice")
    create_user("bob")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    client.post("/", data={
        "description": "Broken streetlight",
        "street": "Main Road",
        "contacts": ""
    })

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    client.get("/logout")

    client.post("/login", data={
        "username": "bob",
        "password": "Password123!"
    })

    response = client.post(f"/issues/{issue_id}/delete")

    assert response.status_code == 403

    with client.application.app_context():
        assert Issue.query.count() == 1


def test_get_request_cannot_delete_issue(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    client.post("/", data={
        "description": "Broken streetlight",
        "street": "Main Road",
        "contacts": ""
    })

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    response = client.get(f"/issues/{issue_id}/delete")

    assert response.status_code == 405

    with client.application.app_context():
        assert Issue.query.count() == 1
        
        
def test_user_can_upload_issue_image(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    # Create a small PNG image in memory
    image_bytes = BytesIO()

    image = Image.new("RGB", (100, 100), color="red")
    image.save(image_bytes, format="PNG")
    image_bytes.seek(0)

    response = client.post(
        "/",
        data={
            "description": "Broken streetlight",
            "street": "Main Road",
            "contacts": "",
            "image": (image_bytes, "test.png")
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Issue reported successfully." in response.data

    with client.application.app_context():
        issue = Issue.query.first()

        assert issue is not None
        assert issue.image is not None
        assert issue.image.endswith(".png")

        image_path = (
            Path(client.application.config["UPLOAD_FOLDER"])
            / issue.image
        )

        assert image_path.exists()
        
        
def test_user_cannot_view_another_users_issue_image(
    client, create_user
):
    create_user("alice")
    create_user("bob")

    # Alice logs in and uploads an image.
    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    image_bytes = BytesIO()
    image = Image.new("RGB", (100, 100), color="red")
    image.save(image_bytes, format="PNG")
    image_bytes.seek(0)

    client.post(
        "/",
        data={
            "description": "Broken streetlight",
            "street": "Main Road",
            "contacts": "",
            "image": (image_bytes, "test.png")
        },
        content_type="multipart/form-data"
    )

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    # Alice logs out. Bob logs in.
    client.get("/logout")

    client.post("/login", data={
        "username": "bob",
        "password": "Password123!"
    })

    # Bob attempts to view Alice's image.
    response = client.get(
        f"/issues/{issue_id}/image"
    )

    assert response.status_code == 403
    
    
    def test_user_can_view_their_own_issue_image(client, create_user):
        create_user("alice")

        client.post("/login", data={
            "username": "alice",
            "password": "Password123!"
        })

        image_bytes = BytesIO()
        image = Image.new("RGB", (100, 100), color="red")
        image.save(image_bytes, format="PNG")
        image_bytes.seek(0)

        client.post(
            "/",
            data={
                "description": "Broken streetlight",
                "street": "Main Road",
                "contacts": "",
                "image": (image_bytes, "test.png")
            },
            content_type="multipart/form-data"
        )

        with client.application.app_context():
            issue = Issue.query.first()
            issue_id = issue.id

        response = client.get(f"/issues/{issue_id}/image")

        assert response.status_code == 200
        assert response.mimetype == "image/png"


def test_admin_can_view_another_users_issue_image(client, create_user):
    create_user("alice")
    create_user("admin", role="admin")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    image_bytes = BytesIO()
    image = Image.new("RGB", (100, 100), color="red")
    image.save(image_bytes, format="PNG")
    image_bytes.seek(0)

    client.post(
        "/",
        data={
            "description": "Broken streetlight",
            "street": "Main Road",
            "contacts": "",
            "image": (image_bytes, "test.png")
        },
        content_type="multipart/form-data"
    )

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

    client.get("/logout")

    client.post("/login", data={
        "username": "admin",
        "password": "Password123!"
    })

    response = client.get(f"/issues/{issue_id}/image")

    assert response.status_code == 200
    assert response.mimetype == "image/png"
    
    
def test_invalid_image_format_is_rejected(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    fake_file = BytesIO(b"This is not an image.")

    response = client.post(
        "/",
        data={
            "description": "Broken streetlight",
            "street": "Main Road",
            "contacts": "",
            "image": (fake_file, "fake.txt")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Invalid image." in response.data

    with client.application.app_context():
        assert Issue.query.count() == 0
        
def test_image_over_5mb_is_rejected(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    large_file = BytesIO(b"A" * (5 * 1024 * 1024 + 1))

    response = client.post(
        "/",
        data={
            "description": "Broken streetlight",
            "street": "Main Road",
            "contacts": "",
            "image": (large_file, "large.png")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 413

    with client.application.app_context():
        assert Issue.query.count() == 0
        
        
def test_deleting_issue_also_deletes_its_image(client, create_user):
    create_user("alice")

    client.post("/login", data={
        "username": "alice",
        "password": "Password123!"
    })

    image_bytes = BytesIO()
    image = Image.new("RGB", (100, 100), color="red")
    image.save(image_bytes, format="PNG")
    image_bytes.seek(0)

    client.post(
        "/",
        data={
            "description": "Broken streetlight",
            "street": "Main Road",
            "contacts": "",
            "image": (image_bytes, "test.png")
        },
        content_type="multipart/form-data"
    )

    with client.application.app_context():
        issue = Issue.query.first()
        issue_id = issue.id

        image_path = (
            Path(client.application.config["UPLOAD_FOLDER"])
            / issue.image
        )

        assert image_path.exists()

    response = client.post(
        f"/issues/{issue_id}/delete",
        follow_redirects=True
    )

    assert response.status_code == 200

    with client.application.app_context():
        assert Issue.query.count() == 0
        assert not image_path.exists()