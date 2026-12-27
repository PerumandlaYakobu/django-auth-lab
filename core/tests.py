import base64

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


def basic_header(username, password):
    creds = base64.b64encode(f"{username}:{password}".encode()).decode()
    return f"Basic {creds}"


class AllAuthMethodsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="password123")
        self.client = APIClient()

    def test_frontend_home_renders(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Django Auth Lab")

    def test_register_and_overview(self):
        res = self.client.post(
            "/api/register/",
            {"username": "newuser", "email": "new@example.com", "password": "secret"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        overview = self.client.get("/api/overview/")
        self.assertEqual(overview.status_code, 200)
        self.assertIn("counts", overview.data)

    def test_1_global_basic_auth_crud(self):
        # Unauthenticated must fail (inherits global BasicAuthentication + IsAuthenticated)
        self.assertEqual(self.client.get("/api/basic/items/").status_code, 401)

        auth = basic_header("tester", "password123")
        create = self.client.post(
            "/api/basic/items/",
            {"title": "Basic Item", "description": "Created via global basic"},
            format="json",
            HTTP_AUTHORIZATION=auth,
        )
        self.assertEqual(create.status_code, 201)
        item_id = create.data["item"]["id"]

        listed = self.client.get("/api/basic/items/", HTTP_AUTHORIZATION=auth)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.data["items"]), 1)

        deleted = self.client.delete(f"/api/basic/items/{item_id}/", HTTP_AUTHORIZATION=auth)
        self.assertEqual(deleted.status_code, 200)

    def test_2_view_specific_auth_overrides(self):
        # Public endpoint works without any auth (overrides global Basic Auth!)
        pub = self.client.get("/api/view-specific/public/")
        self.assertEqual(pub.status_code, 200)

        # GET /items/ is public read-only
        self.assertEqual(self.client.get("/api/view-specific/items/").status_code, 200)

        # POST /items/ without auth fails (403 because SessionAuthentication is first)
        self.assertEqual(
            self.client.post("/api/view-specific/items/", {"title": "No"}, format="json").status_code,
            403,
        )

        # POST /items/ with Basic succeeds
        auth = basic_header("tester", "password123")
        create = self.client.post(
            "/api/view-specific/items/",
            {"title": "View Specific Item"},
            format="json",
            HTTP_AUTHORIZATION=auth,
        )
        self.assertEqual(create.status_code, 201)
        item_id = create.data["item"]["id"]

        # DELETE with Basic MUST fail (only Token or JWT allowed on detail view!)
        self.assertEqual(
            self.client.delete(f"/api/view-specific/items/{item_id}/", HTTP_AUTHORIZATION=auth).status_code,
            401,
        )

        # DELETE with DRF Token succeeds
        tok_res = self.client.post(
            "/api/token/login/", {"username": "tester", "password": "password123"}, format="json"
        )
        token = tok_res.data["token"]
        self.assertEqual(
            self.client.delete(
                f"/api/view-specific/items/{item_id}/", HTTP_AUTHORIZATION=f"Token {token}"
            ).status_code,
            200,
        )

    def test_3_token_auth_crud_and_revoke(self):
        self.assertEqual(self.client.get("/api/token/items/").status_code, 401)

        login_res = self.client.post(
            "/api/token/login/", {"username": "tester", "password": "password123"}, format="json"
        )
        self.assertEqual(login_res.status_code, 200)
        token = login_res.data["token"]
        hdr = f"Token {token}"

        create = self.client.post(
            "/api/token/items/", {"title": "Token Item"}, format="json", HTTP_AUTHORIZATION=hdr
        )
        self.assertEqual(create.status_code, 201)
        item_id = create.data["item"]["id"]

        self.assertEqual(len(self.client.get("/api/token/items/", HTTP_AUTHORIZATION=hdr).data["items"]), 1)
        self.assertEqual(self.client.delete(f"/api/token/items/{item_id}/", HTTP_AUTHORIZATION=hdr).status_code, 200)

        # Revoke token
        self.assertEqual(self.client.post("/api/token/logout/", HTTP_AUTHORIZATION=hdr).status_code, 200)
        self.assertEqual(self.client.get("/api/token/items/", HTTP_AUTHORIZATION=hdr).status_code, 401)

    def test_4_session_auth_crud(self):
        # Unauthenticated session returns 403 on SessionAuthentication
        self.assertEqual(self.client.get("/api/session/items/").status_code, 403)
        self.assertFalse(self.client.get("/api/session/whoami/").data["authenticated"])

        login_res = self.client.post(
            "/api/session/login/", {"username": "tester", "password": "password123"}, format="json"
        )
        self.assertEqual(login_res.status_code, 200)
        self.assertTrue(self.client.get("/api/session/whoami/").data["authenticated"])

        create = self.client.post("/api/session/items/", {"title": "Session Item"}, format="json")
        self.assertEqual(create.status_code, 201)
        item_id = create.data["item"]["id"]

        self.assertEqual(len(self.client.get("/api/session/items/").data["items"]), 1)
        self.assertEqual(self.client.delete(f"/api/session/items/{item_id}/").status_code, 200)

        self.assertEqual(self.client.post("/api/session/logout/").status_code, 200)
        self.assertFalse(self.client.get("/api/session/whoami/").data["authenticated"])

    def test_5_jwt_auth_crud_and_refresh(self):
        self.assertEqual(self.client.get("/api/jwt/items/").status_code, 401)

        tok_res = self.client.post(
            "/api/jwt/token/", {"username": "tester", "password": "password123"}, format="json"
        )
        self.assertEqual(tok_res.status_code, 200)
        access = tok_res.data["access"]
        refresh = tok_res.data["refresh"]
        hdr = f"Bearer {access}"

        # Verify & Refresh
        self.assertEqual(
            self.client.post("/api/jwt/token/verify/", {"token": access}, format="json").status_code,
            200,
        )
        refresh_res = self.client.post("/api/jwt/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(refresh_res.status_code, 200)
        self.assertIn("access", refresh_res.data)

        # CRUD
        create = self.client.post(
            "/api/jwt/items/", {"title": "JWT Item"}, format="json", HTTP_AUTHORIZATION=hdr
        )
        self.assertEqual(create.status_code, 201)
        item_id = create.data["item"]["id"]

        self.assertEqual(len(self.client.get("/api/jwt/items/", HTTP_AUTHORIZATION=hdr).data["items"]), 1)
        self.assertEqual(self.client.delete(f"/api/jwt/items/{item_id}/", HTTP_AUTHORIZATION=hdr).status_code, 200)
