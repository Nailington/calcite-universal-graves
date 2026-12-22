import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import tomllib
import zipfile


def call(method, **arguments):
    connection = http.client.HTTPSConnection("calcitemc.com", timeout=120)
    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": method, "arguments": arguments},
    })
    headers = {
        "Authorization": "Bearer " + os.environ["CALCITE_CREATOR_KEY"],
        "Content-Type": "application/json",
    }
    try:
        connection.request("POST", "/mcp", body, headers)
        response = connection.getresponse()
        if response.status != 200:
            raise SystemExit(f"{method}: Studio returned HTTP {response.status}")
        result = json.load(response).get("result")
    finally:
        connection.close()
    if not result or result.get("isError"):
        reason = result["content"][0]["text"] if result else "invalid_response"
        raise SystemExit(f"{method}: {reason}")
    return result["structuredContent"]["data"]


def main():
    if not os.environ.get("CALCITE_CREATOR_KEY"):
        raise SystemExit("Configure CALCITE_CREATOR_KEY in the studio environment.")
    tag = os.environ["RELEASE_TAG"]
    project = "universal_graves"
    bundle = Path("universal_graves.calcite")
    with zipfile.ZipFile(bundle) as archive:
        manifest = tomllib.loads(archive.read("plugin.toml").decode())
    if manifest["id"] != project or tag != "v" + manifest["version"]:
        raise SystemExit("Release tag or plugin ID does not match the bundle.")
    data = bundle.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    for release in call("list_releases", project=project):
        if release["version"] == manifest["version"]:
            if release["sha256"] == digest and release["state"] in ("pending", "approved", "published"):
                print("Already submitted:", release["state"], digest)
                return
            raise SystemExit("This version already exists in Studio. Check its review before retrying.")
    draft = call("get_project", project=project)
    if draft["id"] != project or draft["kind"] != "port":
        raise SystemExit("Expected the Universal Graves port draft.")
    review = call("upload_release", project=project, revision=draft["revision"],
                  tag=tag, bundle=base64.b64encode(data).decode())
    if review["sha256"] != digest or review["id"] != project:
        raise SystemExit("Studio returned an unexpected receipt.")
    print("Studio:", review["state"], digest)
    if review["state"] not in ("pending", "approved", "published"):
        raise SystemExit("Check the submission in Creator Studio.")


if __name__ == "__main__":
    main()
