// Agentens eneste vej ud af det lukkede netværk. Tillader kun AI-modellen, alt andet afvises.
const http = require("node:http");
const net = require("node:net");

const ALLOWED = "api.anthropic.com:443";

const server = http.createServer((req, res) => {
  res.writeHead(403).end("Ikke tilladt\n");
});

server.on("connect", (req, client, head) => {
  client.on("error", () => client.destroy());
  if (req.url !== ALLOWED) {
    console.log(`AFVIST ${req.url}`);
    client.end("HTTP/1.1 403 Forbidden\r\n\r\n");
    return;
  }
  const [host, port] = ALLOWED.split(":");
  const upstream = net.connect(Number(port), host, () => {
    client.write("HTTP/1.1 200 Connection Established\r\n\r\n");
    upstream.write(head);
    upstream.pipe(client);
    client.pipe(upstream);
  });
  upstream.on("error", () => client.destroy());
  client.on("close", () => upstream.destroy());
});

server.listen(3128, () => console.log(`Proxy klar, kun ${ALLOWED}`));
