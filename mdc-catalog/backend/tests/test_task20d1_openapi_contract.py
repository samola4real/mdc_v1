"""Regression checks for the Marketplace OpenAPI documentation revision 20D1."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile

import yaml
from django.test import SimpleTestCase
from jsonschema import Draft202012Validator

_ROOT = Path(__file__).resolve().parents[3]
_CONTRACTS = _ROOT / "mdc-catalog/docs/contracts_v2"
_MARKETPLACE = _CONTRACTS / "Marketplace"
_ORIGINAL = _MARKETPLACE / "03_OpenAPI_v2.0.yaml"
_REVISION = _MARKETPLACE / "revisions/20D1"
_SUCCESSOR = _REVISION / "03_OpenAPI_v2.0.1.yaml"
_ARCHIVE = _REVISION / "MDC_v2_Marketplace_Developer_Package_20D1.zip"
_VALIDATION = "/api/provider-publication/validation"
_REGISTRATION = "/api/provider-publication"
_FAILURE_REF = {"$ref": "#/components/schemas/Failure"}
# These are the manifest blobs in the accepted Task 20D Git tree.
_MANIFESTS = {
    "APPROVED_GIT_BLOBS.txt": ("37f15f73b62bbcae8a19e6f21cc74cf3655ddc93", 33),
    "APPROVED_GIT_BLOBS_20B.txt": ("98a2d919249c54e99fc21621dcf996c01a1964f6", 14),
    "APPROVED_GIT_BLOBS_20C.txt": ("5d889d49bd9a6a03f2938aea753c329781c226c3", 36),
}


def _git_blob_id(data):
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def _references(node):
    if isinstance(node, dict):
        if "$ref" in node:
            yield node["$ref"]
        for value in node.values():
            yield from _references(value)
    elif isinstance(node, list):
        for value in node:
            yield from _references(value)


class Task20D1OpenAPIContractTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.original = yaml.safe_load(_ORIGINAL.read_bytes())
        cls.successor = yaml.safe_load(_SUCCESSOR.read_bytes())
        cls.validation = cls.successor["paths"][_VALIDATION]["post"]
        cls.registration = cls.successor["paths"][_REGISTRATION]["post"]

    def test_validation_is_read_only_and_has_no_conflict_response(self):
        self.assertEqual(set(self.successor["paths"][_VALIDATION]), {"post"})
        self.assertEqual(set(self.validation["responses"]), {"200", "400"})
        for phrase in (
            "read-only",
            "does not reserve a provider ID",
            "does not guarantee provider identity availability",
            "Duplicate identity detection occurs during registration",
        ):
            self.assertIn(phrase, self.validation["description"])

    def test_registration_retains_its_statuses_and_failure_schema(self):
        self.assertEqual(set(self.successor["paths"][_REGISTRATION]), {"post"})
        self.assertEqual(set(self.registration["responses"]), {"201", "400", "409", "503"})
        self.assertEqual(
            self.registration["responses"]["409"]["content"]["application/json"]["schema"],
            _FAILURE_REF,
        )

    def test_schema_structure_references_and_embedded_examples_are_preserved(self):
        self.assertEqual(self.successor["openapi"], "3.1.0")
        expected = deepcopy(self.original)
        operation = expected["paths"][_VALIDATION]["post"]
        del operation["responses"]["409"]
        operation["description"] = self.validation["description"]
        operation["responses"]["200"]["description"] = "Publication payload is valid"
        operation["responses"]["400"]["description"] = (
            "Invalid publication payload or applicable request validation failure"
        )
        self.assertEqual(self.successor, expected)
        components = self.successor["components"]
        bundle = json.loads((_MARKETPLACE / "schemas/contract.schema.json").read_bytes())
        self.assertEqual(components["schemas"], bundle["components"]["schemas"])
        self.assertEqual(len(components["schemas"]), 145)
        for schema in components["schemas"].values():
            Draft202012Validator.check_schema(schema)

        for reference in set(_references(self.successor)):
            self.assertTrue(reference.startswith("#/"), reference)
            node = self.successor
            for key in reference[2:].split("/"):
                node = node[key.replace("~1", "/").replace("~0", "~")]

        validated = 0
        for methods in self.successor["paths"].values():
            for operation in methods.values():
                scopes = [*operation["responses"].values()]
                if "requestBody" in operation:
                    scopes.append(operation["requestBody"])
                for scope in scopes:
                    media = scope.get("content", {}).get("application/json")
                    if not media:
                        continue
                    validator = Draft202012Validator({**media["schema"], "components": components})
                    examples = [media["example"]] if "example" in media else []
                    examples.extend(example["value"] for example in media.get("examples", {}).values())
                    for example in examples:
                        validator.validate(example)
                        validated += 1
        self.assertEqual(validated, 21)

    def test_standalone_validation_and_registration_examples(self):
        for operation, status, filename in (
            (self.validation, "200", "validation_200.json"),
            (self.validation, "400", "validation_400.json"),
            (self.registration, "409", "registration_409.json"),
        ):
            with self.subTest(filename=filename):
                example = json.loads((_MARKETPLACE / "examples/responses" / filename).read_bytes())
                media = operation["responses"][status]["content"]["application/json"]
                Draft202012Validator({
                    **media["schema"], "components": self.successor["components"],
                }).validate(example)
                if status == "409":
                    self.assertEqual(example["error"]["code"], "provider_already_exists")

    def test_hashes_of_approved_source_artifacts(self):
        def assert_blob(path, expected):
            data = path.read_bytes()
            # A Windows checkout may use CRLF even when the pinned blob uses LF.
            self.assertIn(expected, {
                _git_blob_id(data), _git_blob_id(data.replace(b"\r\n", b"\n")),
            }, str(path.relative_to(_ROOT)))

        assert_blob(_ORIGINAL, "f2f77f64a58bd099dc35985b0a5a7a477c511c53")
        assert_blob(_MARKETPLACE / "schemas/contract.schema.json", "1cef38125d231f08f547ccaab0116e90820aa168")
        verified = set()
        for filename, (manifest_blob, count) in _MANIFESTS.items():
            manifest = _CONTRACTS / filename
            assert_blob(manifest, manifest_blob)
            lines = [
                line.split("  ", 1) for line in manifest.read_text(encoding="utf-8").splitlines()
                if line and not line.startswith("#")
            ]
            self.assertEqual(len(lines), count)
            for blob, relative in lines:
                assert_blob(_ROOT / relative, blob)
                verified.add(relative)
        self.assertEqual(len(verified), 83)

    def test_revision_checksums_and_packaged_successor(self):
        checksums = dict(
            (name, digest)
            for digest, name in (
                line.split("  ", 1)
                for line in (_REVISION / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
            )
        )
        self.assertEqual(set(checksums), {_SUCCESSOR.name, _ARCHIVE.name})
        for path in (_SUCCESSOR, _ARCHIVE):
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), checksums[path.name])
        with ZipFile(_ARCHIVE) as archive:
            self.assertEqual(len(set(archive.namelist())), 78)
            self.assertEqual(len(archive.infolist()), 78)
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read(_ORIGINAL.name), _SUCCESSOR.read_bytes())
