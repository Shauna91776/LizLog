
def test_user_can_register(client):
    response = client.post("/sign-up", data={
        "username": "testuser",
        "password": "Password123!",
        "confirm_password": "Password123!"
    }, follow_redirects=True)

    assert response.status_code == 200


def test_user_can_login(client, create_user):
    create_user("testuser")

    response = client.post("/login", data={
        "username": "testuser",
        "password": "Password123!"
    }, follow_redirects=True)

    assert response.status_code == 200


def test_invalid_login_is_rejected(client, create_user):
    create_user("testuser")

    response = client.post("/login", data={
        "username": "testuser",
        "password": "WrongPassword!"
    })

    assert b"Invalid username or password." in response.data
    
    
def test_login_creates_permanent_session(client, create_user):
    create_user("testuser")

    client.post("/login", data={
        "username": "testuser",
        "password": "Password123!"
    })

    with client.session_transaction() as session:
        assert session.permanent is True
        
        
def test_registration_creates_permanent_session(client):
    client.post("/sign-up", data={
        "username": "newuser",
        "password": "Password123!",
        "confirm_password": "Password123!"
    })

    with client.session_transaction() as session:
        assert session.permanent is True
        
    
def test_logout_clears_session(client, create_user):
    create_user("testuser")

    client.post("/login", data={
        "username": "testuser",
        "password": "Password123!"
    })

    client.get("/logout")

    with client.session_transaction() as session:
        assert "_user_id" not in session
        

def test_session_cookie_security_settings(client):
    config = client.application.config

    assert config["SESSION_COOKIE_HTTPONLY"] is True
    assert config["SESSION_COOKIE_SECURE"] is False
    assert config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert config["PERMANENT_SESSION_LIFETIME"].total_seconds() == 1800
    
    
def test_post_without_csrf_token_is_rejected(client):
    client.application.config["WTF_CSRF_ENABLED"] = True

    response = client.post("/sign-up", data={
        "username": "testuser",
        "password": "Password123!",
        "confirm_password": "Password123!"
    })

    assert response.status_code == 400
    
    
def test_registration_rejects_invalid_username(client):
    response = client.post("/sign-up", data={
        "username": "bad user!",
        "password": "Password123!",
        "confirm_password": "Password123!"
    })

    assert b"only letters, numbers, and underscores" in response.data


def test_login_rejects_invalid_username(client):
    response = client.post("/login", data={
        "username": "bad user!",
        "password": "Password123!"
    })

    assert b"Invalid username or password." in response.data
    
    

def test_dashboard_rejects_empty_street(client, create_user):
    create_user("testuser")

    client.post("/login", data={
        "username": "testuser",
        "password": "Password123!"
    })

    response = client.post("/", data={
        "description": "Broken streetlight",
        "street": "   ",
        "contacts": ""
    })

    assert b"Street cannot be empty." in response.data
