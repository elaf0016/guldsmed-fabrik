# Image til coding agenten og til proxyen. Bygges af runneren, når den starter.
FROM node:24-slim
RUN npm install -g @anthropic-ai/claude-code@2.1.337 && npm cache clean --force
COPY proxy.js /opt/proxy.js
RUN mkdir -p /work/shop && chown -R node:node /work
USER node
WORKDIR /work
