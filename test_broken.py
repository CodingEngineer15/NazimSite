import requests
from app import POSTS

BASE_URL = "http://127.0.0.1:5000"

def check_posts():
    print("Checking live server...\n")

    errors = []

    for post in POSTS:
        url = f"{BASE_URL}/post/{post.slug}"

        try:
            response = requests.get(url)

            if response.status_code != 200:
                errors.append((url, response.status_code))
                print(f"❌ ERROR: {url} -> {response.status_code}")
            else:
                print(f"✅ OK: {url}")

        except Exception as e:
            errors.append((url, str(e)))
            print(f"💥 FAILED: {url} -> {e}")

    print("\n--- Summary ---")

    if not errors:
        print("🎉 All posts are working!")
    else:
        print(f"{len(errors)} issues found:\n")
        for url, issue in errors:
            print(f"{url} -> {issue}")


if __name__ == "__main__":
    check_posts()
