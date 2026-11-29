from api_client import ApiClient, ApiClientError


def main():
    client = ApiClient()

    username = input("Enter a GitHub username: ").strip()

    try:
        profile = client.get_user_profile(username)

        print("\n--- GitHub Profile ---")
        print(f"Name: {profile.get('name') or 'Not provided'}")
        print(f"Username: {profile.get('login')}")
        print(f"Public repositories: {profile.get('public_repos')}")

        repositories = client.get_user_repositories(username)

        print("\n--- Public Repositories ---")

        for repository in repositories:
            print(f"- {repository.get('name')}")

    except ApiClientError as error:
        print(f"\nClientBridge error: {error}")


if __name__ == "__main__":
    main()