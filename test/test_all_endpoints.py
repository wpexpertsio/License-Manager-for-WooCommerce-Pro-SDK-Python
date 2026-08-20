#!/usr/bin/env python3
"""Integration tests for all v2 + v1 public endpoints (parity with Node/Ruby SDKs)."""

from __future__ import annotations

import json
import os
import socket
import sys
import time
from typing import Any, Callable, Dict, Optional

from lmw_sdk_python import LicenseManagerClient, LicenseManagerPublicClient
from lmw_sdk_python.exceptions import LicenseManagerException

stats = {"passed": 0, "failed": 0, "skipped": 0}


def env(name: str) -> str:
    value = os.environ.get(name, "")
    return value.strip() if value else ""


def run_mutations() -> bool:
    return env("LMW_RUN_MUTATIONS") == "1" or env("LMW_RUN_WRITES") == "1"


def extract_activation_token(data: Any) -> Optional[str]:
    if not isinstance(data, dict):
        return None
    activation = data.get("activationData") or data.get("activation_data")
    if isinstance(activation, dict) and activation.get("token"):
        return str(activation["token"])
    if data.get("token"):
        return str(data["token"])
    return None


def run_test(name: str, fn: Callable[[], Any]) -> None:
    sys.stdout.write(f"[{name}] ")
    sys.stdout.flush()
    start = time.time()
    try:
        fn()
        elapsed = int((time.time() - start) * 1000)
        print(f"OK ({elapsed} ms)")
        stats["passed"] += 1
    except Exception as exc:
        elapsed = int((time.time() - start) * 1000)
        print(f"FAIL ({elapsed} ms)")
        print(f"    {exc}")
        if isinstance(exc, LicenseManagerException) and exc.status_code:
            print(f"    HttpStatusCode: {exc.status_code}")
        stats["failed"] += 1


def run_skip_404(name: str, fn: Callable[[], Any], hint: str) -> None:
    sys.stdout.write(f"[{name}] ")
    sys.stdout.flush()
    start = time.time()
    try:
        fn()
        elapsed = int((time.time() - start) * 1000)
        print(f"OK ({elapsed} ms)")
        stats["passed"] += 1
    except LicenseManagerException as exc:
        elapsed = int((time.time() - start) * 1000)
        if exc.status_code == 404:
            print(f"SKIP ({elapsed} ms) — HTTP 404.")
            print(f"    {hint}")
            stats["skipped"] += 1
        else:
            print(f"FAIL ({elapsed} ms)")
            print(f"    {exc}")
            stats["failed"] += 1
    except Exception as exc:
        elapsed = int((time.time() - start) * 1000)
        print(f"FAIL ({elapsed} ms)")
        print(f"    {exc}")
        stats["failed"] += 1


def main() -> int:
    store_url = env("LMW_STORE_URL")
    consumer_key = env("LMW_CONSUMER_KEY")
    consumer_secret = env("LMW_CONSUMER_SECRET")

    if not store_url or not consumer_key or not consumer_secret:
        print("Missing LMW_STORE_URL, LMW_CONSUMER_KEY, or LMW_CONSUMER_SECRET.")
        print("Copy .env.example to .env or use run-local-env.bat, then run this script.")
        return 2

    client = LicenseManagerClient(
        store_url=store_url,
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
    )

    license_key = env("LMW_LICENSE_KEY")
    gen_id = env("LMW_GENERATOR_ID")
    customer_id = env("LMW_CUSTOMER_ID")
    app_id = env("LMW_APPLICATION_ID")
    runtime_token = env("LMW_ACTIVATION_TOKEN") or env("LMW_APPLICATION_DOWNLOAD_TOKEN")
    mutations = run_mutations()

    print(f"Store: {store_url}")
    print(f"Mutations: {mutations}")
    print("--- v2 (WooCommerce query-string auth) ---\n")

    run_test("GET v2/licenses", lambda: client.licenses.list({"per_page": 5}))

    if license_key:
        run_test("GET v2/licenses/{license_key}", lambda: client.licenses.get(license_key))
        run_test("GET v2/licenses/validate/{license_key}", lambda: client.licenses.validate(license_key))

        if mutations:
            def activate_and_capture() -> None:
                nonlocal runtime_token
                res = client.licenses.activate(license_key)
                token = extract_activation_token(res)
                if token:
                    runtime_token = token

            run_test("GET v2/licenses/activate/{license_key}", activate_and_capture)
        else:
            print("[skip] GET v2/licenses/activate — set LMW_RUN_MUTATIONS=1")
    else:
        print("[skip] license routes need LMW_LICENSE_KEY")

    if mutations:
        post_json = env("LMW_POST_LICENSE_JSON")
        if post_json:
            run_test("POST v2/licenses", lambda: client.licenses.create(json.loads(post_json)))
        else:
            print("[skip] POST v2/licenses — set LMW_POST_LICENSE_JSON")

        put_json = env("LMW_PUT_LICENSE_JSON")
        if license_key and put_json:
            run_test("PUT v2/licenses/{license_key}", lambda: client.licenses.update(license_key, json.loads(put_json)))
        elif license_key:
            print("[skip] PUT v2/licenses — set LMW_PUT_LICENSE_JSON")

        delete_key = env("LMW_DELETE_LICENSE_KEY")
        if delete_key:
            run_test("DELETE v2/licenses/{license_key}", lambda: client.licenses.delete(delete_key))
        else:
            print("[skip] DELETE v2/licenses — set LMW_DELETE_LICENSE_KEY")

    run_test("GET v2/generators", lambda: client.generators.list())

    if gen_id:
        run_test("GET v2/generators/{id}", lambda: client.generators.get(gen_id))
        if mutations:
            run_test(
                "POST v2/generators/{id}/generate",
                lambda: client.generators.generate(gen_id, {"amount": 1, "save": False}),
            )
        if mutations and env("LMW_POST_GENERATOR_JSON"):
            run_test("POST v2/generators", lambda: client.generators.create(json.loads(env("LMW_POST_GENERATOR_JSON"))))
        elif mutations:
            print("[skip] POST v2/generators — set LMW_POST_GENERATOR_JSON")
        if mutations and env("LMW_PUT_GENERATOR_JSON"):
            run_test("PUT v2/generators/{id}", lambda: client.generators.update(gen_id, json.loads(env("LMW_PUT_GENERATOR_JSON"))))
        elif mutations:
            print("[skip] PUT v2/generators/{id} — set LMW_PUT_GENERATOR_JSON")
        if mutations and env("LMW_DELETE_GENERATOR_ID"):
            run_test("DELETE v2/generators/{id}", lambda: client.generators.delete(env("LMW_DELETE_GENERATOR_ID")))
        elif mutations:
            print("[skip] DELETE v2/generators/{id} — set LMW_DELETE_GENERATOR_ID")
    else:
        print("[skip] generator id routes need LMW_GENERATOR_ID")

    if customer_id:
        run_test("GET v2/customers/{customer_id}/licenses", lambda: client.customers.get_licenses(customer_id))
    else:
        print("[skip] GET v2/customers/{id}/licenses needs LMW_CUSTOMER_ID")

    if license_key:
        run_skip_404(
            "GET v2/products/update/{license_key}",
            lambda: client.products.update(license_key),
            "404 = no update package configured.",
        )

        def check_product_download_url() -> None:
            url = client.products.download_url(license_key)
            if "products/download/latest" not in url:
                raise RuntimeError(f"Invalid download URL: {url}")

        run_test("GET v2/products/download/latest/{license_key}", check_product_download_url)

        if mutations:
            run_test(
                "POST v2/products/ping",
                lambda: client.products.ping(
                    {
                        "license_key": license_key,
                        "product_name": "IntegrationRunner",
                        "host": "python-sdk.local",
                    }
                ),
            )

    if app_id:
        run_test("GET v2/application/{application_id}", lambda: client.applications.get(app_id))

        if runtime_token:

            def check_application_download() -> None:
                sdk_url = client.applications.download_url(app_id, runtime_token)
                info = client.applications.get(app_id, {"activation_token": runtime_token})
                api_url = info.get("download_url") or info.get("downloadUrl") if isinstance(info, dict) else None
                if not api_url:
                    raise RuntimeError("No download_url in application response")
                if "application/download/" not in sdk_url:
                    raise RuntimeError(f"SDK URL wrong: {sdk_url}")

            run_test("GET v2/application/download/{activation_token}", check_application_download)
        else:
            print("[skip] application download — need token (activate or LMW_ACTIVATION_TOKEN)")
            stats["skipped"] += 1
    else:
        print("[skip] GET v2/application/{id} needs LMW_APPLICATION_ID")

    if mutations and license_key:
        run_test("GET v2/licenses/deactivate/{license_key}", lambda: client.licenses.deactivate(license_key))

    print("--- v1 public (lmfwc/v1/public/*, no consumer auth) ---\n")

    public_key = env("LMW_PUBLIC_KEY")
    public_domain = env("LMW_PUBLIC_DOMAIN") or socket.gethostname() or "localhost"

    if not license_key:
        print("[skip] v1/public/* needs LMW_LICENSE_KEY")
    elif not public_key:
        print("[skip] v1/public/* needs LMW_PUBLIC_KEY")
        stats["skipped"] += 1
    else:
        public_client = LicenseManagerPublicClient(store_url=store_url)
        public_core: Dict[str, Any] = {
            "public_key": public_key,
            "license_key": license_key,
            "domain": public_domain,
        }

        run_test("POST v1/public/validate", lambda: public_client.validate(public_core))

        if mutations:
            run_test("POST v1/public/activate", lambda: public_client.activate(public_core))
            run_test("POST v1/public/deactivate", lambda: public_client.deactivate(public_core))

            if runtime_token:
                reactivate_body = {**public_core, "token": runtime_token}
                run_test("POST v1/public/reactivate", lambda: public_client.reactivate(reactivate_body))
            else:
                print("[skip] POST v1/public/reactivate — need LMW_ACTIVATION_TOKEN or v2 activate")
                stats["skipped"] += 1

            installed_body = {**public_core, "product_name": "IntegrationRunner"}
            run_test("POST v1/public/installed", lambda: public_client.installed(installed_body))
        else:
            print("[info] Set LMW_RUN_MUTATIONS=1 for public activate/deactivate/reactivate/installed")

    print("---")
    print(f"Passed: {stats['passed']}, Failed: {stats['failed']}, Skipped: {stats['skipped']}")
    return 1 if stats["failed"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
