const express = require("express");

const app = express();
const port = Number(process.env.PORT || 8000);
const appVersion = process.env.APP_VERSION || "v1";

function isHealthy() {
  return process.env.FAIL_HEALTH !== "true";
}

app.get("/", (_req, res) => {
  res.json({
    project: "2",
    service: "express-supply-chain-demo",
    version: appVersion,
  });
});

app.get("/health", (_req, res) => {
  if (!isHealthy()) {
    return res.status(503).json({
      status: "fail",
      project: "2",
      version: appVersion,
      reason: "FAIL_HEALTH=true",
    });
  }

  return res.status(200).json({
    status: "ok",
    project: "2",
    version: appVersion,
  });
});

if (require.main === module) {
  app.listen(port, () => {
    console.log(`project-2 listening on ${port} (${appVersion})`);
  });
}

module.exports = { app, isHealthy };
