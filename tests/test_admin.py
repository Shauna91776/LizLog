
def test_admin_can_access_admin_dashboard(client, create_user):
    create_user("admin", role="admin")

    client.post("/login", data={
        "username": "admin",
        "password": "Password123!"
    })

    response = client.get("/admin")

    assert response.status_code == 200


def test_normal_user_cannot_access_admin_dashboard(client, create_user):
    create_user("normaluser")

    client.post("/login", data={
        "username": "normaluser",
        "password": "Password123!"
    })

    response = client.get("/admin")

    assert response.status_code == 403