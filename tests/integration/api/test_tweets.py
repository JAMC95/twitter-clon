from __future__ import annotations

import pytest
from httpx import AsyncClient


async def _register_and_login(
    client: AsyncClient, username: str, email: str, password: str = "Secure123"
) -> str:
    """Helper: register user and return access token."""
    await client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": password},
    )
    resp = await client.post("/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]


@pytest.mark.asyncio
@pytest.mark.integration
class TestTweetEndpoints:
    async def test_create_tweet_returns_201(self, client: AsyncClient) -> None:
        token = await _register_and_login(client, "tweeter", "tweeter@test.com")

        response = await client.post(
            "/tweets",
            json={"content": "My first tweet!"},
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["content"] == "My first tweet!"
        assert data["author_username"] == "tweeter"

    async def test_global_feed_returns_200(self, client: AsyncClient) -> None:
        response = await client.get("/tweets")

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    async def test_create_tweet_unauthenticated_returns_401(
        self, client: AsyncClient
    ) -> None:
        response = await client.post("/tweets", json={"content": "No auth"})

        assert response.status_code == 401

    async def test_delete_own_tweet_returns_204(self, client: AsyncClient) -> None:
        token = await _register_and_login(client, "deleter", "deleter@test.com")
        create_resp = await client.post(
            "/tweets",
            json={"content": "Delete me"},
            headers={"Authorization": f"Bearer {token}"},
        )
        tweet_id = create_resp.json()["id"]

        response = await client.delete(
            f"/tweets/{tweet_id}",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 204

    async def test_delete_other_users_tweet_returns_403(
        self, client: AsyncClient
    ) -> None:
        token_a = await _register_and_login(client, "owner", "owner@test.com")
        token_b = await _register_and_login(client, "thief", "thief@test.com")

        create_resp = await client.post(
            "/tweets",
            json={"content": "Owner's tweet"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        tweet_id = create_resp.json()["id"]

        response = await client.delete(
            f"/tweets/{tweet_id}",
            headers={"Authorization": f"Bearer {token_b}"},
        )

        assert response.status_code == 403
