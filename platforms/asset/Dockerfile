FROM mcr.microsoft.com/playwright:v1.66.0-noble@sha256:34fd38488e4367bb217f88795119f8f07eb2822ee8684d7f24d3430945319bbe AS base
WORKDIR /opt/asset
COPY package.json package-lock.json ./

FROM base AS build
RUN npm ci --ignore-scripts --no-fund --no-audit
COPY tsconfig.json ./
COPY src/ src/
RUN npm run build

FROM base AS runtime
LABEL org.opencontainers.image.source="https://github.com/shai-ar/engineering-portfolio" \
      org.opencontainers.image.authors="Shailesh Arora" \
      org.opencontainers.image.title="ASSET" \
      org.opencontainers.image.licenses="LicenseRef-Proprietary"
RUN npm ci --omit=dev --ignore-scripts --no-audit --no-fund && npm cache clean --force && \
    mkdir -p /work/reports && chown -R pwuser:pwuser /work
COPY --from=build /opt/asset/dist/ dist/
COPY examples/ examples/
COPY web/ web/
COPY LICENSE NOTICE.md ./
USER pwuser
WORKDIR /work
ENTRYPOINT ["node","/opt/asset/dist/cli.js"]
CMD ["demo"]
