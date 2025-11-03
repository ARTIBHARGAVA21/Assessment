import secrets

def generate_secret_key():
    try:
        print(secrets.token_urlsafe(48)) 
    except Exception as e:
        print(f"Error generating secret key: {e}")
        return None


if __name__ == "__main__":
    generate_secret_key()

