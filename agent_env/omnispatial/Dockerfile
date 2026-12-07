# syntax=docker/dockerfile:1.7
#
# Agent image with OmniSpatial installed, for the OmniSpatial harness (latch_eval_tools.harness.omnispatial).
# It is the stock agent image (agent_env/Dockerfile, published as BASE_IMAGE) plus three things:
#   1. the `omnispatial` binary (MCP server, environment setup, CLI), built from a pinned source tree;
#   2. OmniSpatial's skills, in /root/.agents/skills (pi reads skills there; /root/.pi is a bind mount at run time), and one
#      extra skill, omnispatial-cli, plus tools.json (the tool list with parameters), because pi has no MCP client:
#      the agent runs each tool as `omnispatial call <tool> <file> --params JSON --session DIR`;
#   3. OmniSpatial's default analysis environments, installed at build time under /root/.omnispatial, so a run does
#      not spend its time budget on first-use installs.
# Nothing from any eval file is copied here: no tasks, no graders, no notes, no answers.
#
# Build (the source tree is a named build context, so the image is pinned to one commit):
#   rm -rf /tmp/omnispatial-src && mkdir /tmp/omnispatial-src
#   git -C /path/to/OmniSpatial archive <commit> | tar -x -C /tmp/omnispatial-src
#   docker buildx build -f agent_env/omnispatial/Dockerfile \
#       --build-context omnispatial=/tmp/omnispatial-src \
#       --build-arg OMNISPATIAL_COMMIT=<commit> \
#       -t omnispatial-benchmark-agent:<commit> agent_env/omnispatial
# Lint without building:  docker buildx build --check ... (same arguments)
#
# Run with the harness:  OMNISPATIAL_AGENT_IMAGE=omnispatial-benchmark-agent:<commit>

ARG BASE_IMAGE=public.ecr.aws/p5z7v3z8/benchmark_agent:latest
ARG RUST_IMAGE=rust:1-bookworm

FROM ${RUST_IMAGE} AS build
# hdf5 is built from source (feature "static"), which needs cmake.
RUN apt-get update && apt-get install -y --no-install-recommends cmake && rm -rf /var/lib/apt/lists/*
COPY --from=omnispatial . /src
WORKDIR /src
# viewer/dist is not part of a git archive; without it the build embeds a placeholder panel, which a headless run never opens.
RUN cargo build --release -p omnispatial-cli

FROM ${BASE_IMAGE}
ARG OMNISPATIAL_COMMIT=unknown
LABEL org.opencontainers.image.title="omnispatial-benchmark-agent" \
      org.opencontainers.image.description="Stock benchmark agent image plus OmniSpatial" \
      org.opencontainers.image.revision="${OMNISPATIAL_COMMIT}"

# Environments live in the image layer, not in a mount: the harness mounts only /workspace and /root/.pi.
ENV OMNISPATIAL_HOME=/root/.omnispatial
COPY --from=build /src/target/release/omnispatial /usr/local/bin/omnispatial
COPY --from=omnispatial /skills/ /root/.agents/skills/
COPY skills/omnispatial-cli/ /root/.agents/skills/omnispatial-cli/
COPY dump_tools.py /tmp/dump_tools.py
RUN python3 /tmp/dump_tools.py /root/.agents/skills/omnispatial-cli/tools.json && rm /tmp/dump_tools.py
COPY --from=omnispatial /NOTICE /LICENSE /usr/share/doc/omnispatial/
COPY --from=omnispatial /LICENSES/ /usr/share/doc/omnispatial/LICENSES/

RUN omnispatial setup && omnispatial doctor --offline
