const test = require("node:test");
const assert = require("node:assert/strict");
const { once } = require("node:events");
const { app } = require("../app/server");

async function withServer(run) {
  const server = app.listen(0);
  await once(server, "listening");
  const address = server.address();
  const base = `http://127.0.0.1:${address.port}`;

  try {
    await run(base);
  } finally {
    await new Promise((resolve, reject) => {
      server.close((error) => (error ? reject(error) : resolve()));
    });
  }
}

test("GET /health returns 200 when FAIL_HEALTH is not true", async () => {
  delete process.env.FAIL_HEALTH;
  process.env.APP_VERSION = "v1";

  await withServer(async (base) => {
    const response = await fetch(`${base}/health`);
    const body = await response.json();

    assert.equal(response.status, 200);
    assert.deepEqual(body, { status: "ok", project: "2", version: "v1" });
  });
});

test("GET /health returns 503 when FAIL_HEALTH=true", async () => {
  process.env.FAIL_HEALTH = "true";
  process.env.APP_VERSION = "broken";

  await withServer(async (base) => {
    const response = await fetch(`${base}/health`);
    const body = await response.json();

    assert.equal(response.status, 503);
    assert.equal(body.status, "fail");
    assert.equal(body.reason, "FAIL_HEALTH=true");
  });
});

test("GET / returns project metadata", async () => {
  delete process.env.FAIL_HEALTH;
  process.env.APP_VERSION = "v1";

  await withServer(async (base) => {
    const response = await fetch(`${base}/`);
    const body = await response.json();

    assert.equal(response.status, 200);
    assert.equal(body.project, "2");
    assert.equal(body.service, "express-supply-chain-demo");
  });
});
