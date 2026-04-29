from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.integration
class TestAuthEndpoints:
    async def test_register_returns_201(self, client: AsyncClient) -> None:
        payload = {
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "Secure123",
        }

        response = await client.post("/auth/register", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "testuser@example.com"
        assert "id" in data

    async def test_register_duplicate_email_returns_409(
        self, client: AsyncClient
    ) -> None:
        payload = {
            "username": "user2",
            "email": "dup@example.com",
            "password": "Secure123",
        }
        await client.post("/auth/register", json=payload)

        payload["username"] = "user3"
        response = await client.post("/auth/register", json=payload)

        assert response.status_code == 409

    async def test_login_returns_token(self, client: AsyncClient) -> None:
        register_payload = {
            "username": "logintest",
            "email": "logintest@example.com",
            "password": "Secure123",
        }
        await client.post("/auth/register", json=register_payload)
        login_payload = {"email": "logintest@example.com", "password": "Secure123"}

        response = await client.post("/auth/login", json=login_payload)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password_returns_401(self, client: AsyncClient) -> None:
        register_payload = {
            "username": "authtest2",
            "email": "authtest2@example.com",
            "password": "Secure123",
        }
        await client.post("/auth/register", json=register_payload)

        response = await client.post(
            "/auth/login",
            json={"email": "authtest2@example.com", "password": "WrongPass1"},
        )

        assert response.status_code == 401
