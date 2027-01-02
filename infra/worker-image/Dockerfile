# syntax=docker/dockerfile:1.7
# Private BlackWhite2_DecompResearch AWS Spot worker image (M2: wibo + WIBO_DRIVE_E + VC 7.1 RTM + VC 6.0 SP5).
# Never push this built image to a public registry; it unpacks copyrighted toolchains from bundle/.

FROM ubuntu:24.04 AS wibo-builder

ARG WIBO_REPO=https://github.com/decompals/wibo.git
ARG WIBO_REF=main

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    ca-certificates \
    cmake \
    g++-multilib \
    gcc-multilib \
    git \
    ninja-build \
    python3 \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    clang \
    libclang-dev \
    lld \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

COPY patch_wibo_drive_e.py /tmp/patch_wibo_drive_e.py
RUN git clone --depth 1 --branch "${WIBO_REF}" "${WIBO_REPO}" /src/wibo \
    && python3 /tmp/patch_wibo_drive_e.py /src/wibo \
    && cmake -S /src/wibo -B /src/wibo/build -G Ninja -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
        -DCMAKE_ASM_FLAGS="-m32" -DCMAKE_C_FLAGS="-m32" -DCMAKE_CXX_FLAGS="-m32" \
        -DCMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld" \
    && ninja -C /src/wibo/build \
    && install -m 0755 /src/wibo/build/wibo /usr/local/bin/wibo

FROM ubuntu:24.04

RUN dpkg --add-architecture i386 \
    && apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        ca-certificates \
        clang \
        git \
        libatomic1:i386 \
        libc6:i386 \
        libgcc-s1:i386 \
        libstdc++6:i386 \
        lld \
        ninja-build \
        python3 \
        python3-pip \
        tar \
        zstd \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m pip install --no-cache-dir --break-system-packages \
        capstone==5.0.9 \
        pefile==2024.8.26 \
        psutil==7.2.2 \
        pyelftools==0.33 \
        pytest==8.4.2 \
        clang-format==22.1.8

COPY --from=wibo-builder /usr/local/bin/wibo /usr/local/bin/wibo
COPY verify-m2.sh /opt/bw2/verify-m2.sh
RUN chmod +x /opt/bw2/verify-m2.sh

# Stage private toolchain archives from build context bundle/ and verify hashes.
COPY bundle/ /tmp/bundle/
RUN set -eu \
    && mkdir -p /opt/bw2/toolchain/VC71_3077 /opt/bw2/toolchain/VC6_SP5 /opt/bw2/toolchain/DXSDK_April2005 \
    && (cd /tmp/bundle && grep -E 'msvc7\.1-3077\.tar\.zst|msvc6\.0-sp5\.tar\.zst|directx9\.0c-apr2005\.tar\.zst' SHA256SUMS | sha256sum -c -) \
    && tar --zstd -xf /tmp/bundle/msvc7.1-3077.tar.zst -C /opt/bw2/toolchain/VC71_3077 --strip-components=1 \
    && tar --zstd -xf /tmp/bundle/msvc6.0-sp5.tar.zst -C /opt/bw2/toolchain/VC6_SP5 --strip-components=1 \
    && tar --zstd -xf /tmp/bundle/directx9.0c-apr2005.tar.zst -C /opt/bw2/toolchain/DXSDK_April2005 --strip-components=1 \
    && rm -rf /tmp/bundle

# Generate M2 Toolchain.stamp covering all 7 VC 7.1 binaries plus VC 6.0 SP5 compiler binaries.
RUN set -eu \
    && { \
        for f in cl.exe c1.dll c1xx.dll c2.dll mspdb71.dll MSVCR71.dll MSVCP71.dll; do \
            path="$(find /opt/bw2/toolchain/VC71_3077 -iname "$f" -print -quit)"; \
            test -n "$path" || { echo "Missing required VC 7.1 binary: $f"; exit 1; }; \
            sha256sum "$path"; \
        done; \
        for f in cl.exe c1.dll c1xx.dll c2.dll; do \
            path="$(find /opt/bw2/toolchain/VC6_SP5 -iname "$f" -print -quit)"; \
            test -n "$path" || { echo "Missing required VC 6.0 SP5 binary: $f"; exit 1; }; \
            sha256sum "$path"; \
        done; \
    } > /opt/bw2/Toolchain.stamp

ENV VC71_ROOT=/opt/bw2/toolchain/VC71_3077 \
    VC6_ROOT=/opt/bw2/toolchain/VC6_SP5 \
    DXSDK_ROOT=/opt/bw2/toolchain/DXSDK_April2005 \
    TOOLCHAIN_STAMP=/opt/bw2/Toolchain.stamp \
    WIBO_BIN=/usr/local/bin/wibo

WORKDIR /workspace
CMD ["/opt/bw2/verify-m2.sh"]
