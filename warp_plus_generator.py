#!/usr/bin/env python3
import httpx, argparse, rich, time
from dataclasses import dataclass

BASE_URL = "https://api.cloudflareclient.com/v0a2223"
HEADERS = {
    "CF-Client-Version": "a-6.11-2223",
    "User-Agent": "okhttp/3.12.1",
    "Accept-Encoding": "gzip",
    "Connection": "Keep-Alive",
}

@dataclass
class GenerateResults:
    account_type: str
    referral_count: int
    license_code: str

def register_single(client: httpx.Client):
    resp = client.post("/reg", headers=HEADERS)
    data = resp.json()
    return data["id"], data["token"], data["account"]["license"]

def generate_key(client: httpx.Client) -> GenerateResults:
    user1_id, user1_token, _ = register_single(client)
    user2_id, user2_token, _ = register_single(client)
    client.patch(f"/reg/{user1_id}", headers={**HEADERS, "Authorization":f"Bearer {user1_token}"}, json={"referrer": user2_id})
    client.delete(f"/reg/{user2_id}", headers={"Authorization":f"Bearer {user2_token}"})
    resp = client.get(f"/reg/{user1_id}/account", headers={"Authorization":f"Bearer {user1_token}"})
    data = resp.json()
    client.delete(f"/reg/{user1_id}", headers={"Authorization":f"Bearer {user1_token}"})
    return GenerateResults(account_type=data.get("account_type", ""),
                           referral_count=data.get("referral_count", 0),
                           license_code=data.get("license", ""))

def main(quantity: int):
    client = httpx.Client(base_url=BASE_URL, timeout=30)
    rich.print("[bold yellow]WARP+ Key Generator[/bold yellow]")
    for i in range(quantity):
        rich.print(f"\n[cyan]Generating key {i+1}/{quantity}…[/cyan]")
        result = generate_key(client)
        rich.print(f"[green]License Key:[/green] {result.license_code}")
        rich.print(f"[green]Quota (GiB):[/green] {result.referral_count}")
        rich.print(f"[green]Account Type:[/green] {result.account_type}")
        time.sleep(5)
    client.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-q", "--quantity", type=int, default=1, help="Number of keys to generate")
    args = parser.parse_args()
    main(args.quantity)
