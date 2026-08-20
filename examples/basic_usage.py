from lmw_sdk_python import LicenseManagerClient


def main() -> None:
    client = LicenseManagerClient(
        store_url="https://your-store.com",
        consumer_key="ck_xxxxxxxxxxxxxxxxxxxxx",
        consumer_secret="cs_xxxxxxxxxxxxxxxxxxxxx",
    )

    licenses = client.licenses.list({"per_page": 5})
    print(licenses)


if __name__ == "__main__":
    main()
