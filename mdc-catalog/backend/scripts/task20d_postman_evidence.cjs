/* Replay the unchanged approved Postman collection on the private Task 20D HTTP runner. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const [artifactDir, contractDir, newmanPath] = process.argv.slice(2);
assert(artifactDir && contractDir && newmanPath, "Supply the artifacts, contract and temporary Newman paths");
const newman = require(path.resolve(newmanPath));
const read = (file) => JSON.parse(fs.readFileSync(file, "utf8"));
const collection = read(path.join(artifactDir, "04_Postman_Collection.json"));
const environment = read(path.join(artifactDir, "05_Postman_Environment.json"));
const baseUrl = "http://mdc20d-postman-api:8000";
const [validation, discovery, registration, lifecycle] = collection.item;
const expectedCounts = new Map([[validation, 17], [discovery, 16], [registration, 16], [lifecycle, 15]]);

assert.equal(environment.values.find(({key}) => key === "allow_mutations").value, "NO");
assert.match(environment.values.find(({key}) => key === "base_url").value, /\.invalid$/);
assert(!collection.event?.length);

for (const [folder, count] of expectedCounts) {
  assert.equal(folder.item.length, count);
  assert(!folder.event?.length);
  for (const item of folder.item) {
    assert.match(item.request.url, /^\{\{base_url\}\}\/api\//);
    for (const event of item.event ?? []) {
      assert(!event.script.exec.some((line) => /pm\.sendRequest/.test(line)));
    }
    const fixture = item.name.match(/^(Validate|Register|Search) ([a-z_]+)$/);
    if (fixture) {
      const [, action, part] = fixture;
      const relative = action === "Search" ? `consumer/${part}_request.json` : `provider/${part}.json`;
      assert.deepEqual(JSON.parse(item.request.body.raw), read(path.join(contractDir, "examples", relative)));
    }
  }
}

function run(folder, allowMutations) {
  return new Promise((resolve, reject) => {
    newman.run({
      collection,
      environment,
      folder: folder.name,
      envVar: [
        {key: "base_url", value: baseUrl},
        {key: "allow_mutations", value: allowMutations ? "YES" : "NO"},
      ],
      ignoreRedirects: true,
      timeoutRequest: 20000,
      reporters: [],
    }, (error, summary) => {
      if (error) reject(error);
      else resolve(summary);
    });
  });
}

async function main() {
  const health = await fetch(`${baseUrl}/api/health`, {redirect: "error"});
  assert.equal(health.status, 200);
  let total = 0;
  let assertions = 0;
  // Run lifecycle before bulk registration because both own the approved spur-gear identity.
  for (const [folder, writes] of [[lifecycle, true], [validation, false], [registration, true], [discovery, false]]) {
    const {run: result} = await run(folder, writes);
    const failures = result.failures.map(({source, error}) => [source.name, error.message]);
    console.log(JSON.stringify({folder: folder.name, requests: result.stats.requests, assertions: result.stats.assertions, failures}));
    assert.equal(result.executions.length, expectedCounts.get(folder));
    assert.deepEqual(failures, []);
    total += result.executions.length;
    assertions += result.stats.assertions.total;
    if (folder === discovery) {
      for (const {item, response} of result.executions) {
        const part = item.name.slice("Search ".length);
        const expected = read(path.join(contractDir, "examples", "consumer", `${part}_response.json`));
        const actual = JSON.parse(response.stream);
        assert.deepEqual(actual, expected);
        console.log(JSON.stringify({part, http: response.code, ids: actual.results.map(({offering_id}) => offering_id)}));
      }
    }
  }
  console.log(JSON.stringify({requests: total, assertions, exactApprovedSearchResponses: 16}));
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
