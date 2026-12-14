// A fixed TCP destination preserves the browser Host, Origin and signed gateway traffic.
// No HTTP parsing, credentials, configurable destinations or access logs.
import { createConnection, createServer } from "node:net";

const server = createServer((browser) => {
  const web = createConnection({ host: "web", port: 3000 });
  const close = () => {
    browser.destroy();
    web.destroy();
  };
  for (const socket of [browser, web]) {
    socket.once("error", close);
    socket.once("close", close);
    socket.setTimeout(120_000, close);
  }
  browser.pipe(web).pipe(browser);
});
server.listen(3000, "0.0.0.0");
