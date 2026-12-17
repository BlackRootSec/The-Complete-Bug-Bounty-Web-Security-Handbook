# Chapter 14: Docker and Container Fundamentals

## 1. Chapter Introduction

Containers are the standard packaging and runtime unit for modern applications. Unlike virtual machines, which emulate full hardware and run a guest kernel per instance, containers use OS-level virtualization: they share the host kernel while isolating user space through Linux namespaces and cgroups. This makes them lightweight, fast to start, and ideal for reproducible security research environments—running a vulnerable web app in a disposable container, testing a configuration change, or spinning up a clean lab for each test case without the overhead of full virtualization.

This chapter covers Docker fundamentals from a defensive, security-research perspective: container architecture, image and layer mechanics, Dockerfile construction, container networking, volumes and bind mounts, non-root execution, and image scanning concepts. Dual-OS coverage is provided for Kali Linux (apt-based Docker Engine) and Windows (Docker Desktop with WSL2 backend), consistent with the book's defensive-only scope: all exercises use local containers only, and no container is ever exposed to a public network.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:

1. Compare containers and virtual machines: OS-level virtualization, shared host kernel, isolated user space, and resource implications.
2. Explain Docker architecture: daemon, client, images, containers, registries (Docker Hub), layers, and union file system.
3. Execute core Docker commands: `docker pull`, `docker run`, `docker ps`, `docker stop`, `docker rm`, `docker rmi`, `docker images`, `docker build`, `docker exec`, `docker logs`, `docker network`, `docker volume`.
4. Write Dockerfiles using `FROM`, `RUN`, `COPY`, `ADD`, `EXPOSE`, `CMD`, `ENTRYPOINT`, `ENV`, `USER`, and `WORKDIR`.
5. Run containers as non-root users (`USER` directive, `USER 1000`) and explain why containers should not run as root.
6. Configure container networking: default bridge network, port publishing (`-p`), and container name resolution on user-defined networks.
7. Use volumes and bind mounts for data persistence, and avoid mounting sensitive host paths.
8. Install and configure Docker Engine on Kali Linux and Docker Desktop on Windows (WSL2 backend).
9. Introduce image scanning as a defensive concept (previewing Chapter 58 Trivy).

---

## 3. Required Prerequisites

- Kali Linux (rolling release) or Windows 10/11 with WSL2 enabled (Chapter 12).
- Administrative/root privileges on the host for Docker installation.
- At least 4 GB RAM available for Docker Engine and containers; 20+ GB free disk for images and containers.
- Familiarity with Linux terminal commands (Chapter 9) and basic networking (Chapters 3–4).
- Internet access for initial image pulls (Docker Hub); thereafter all work is local.

---

## 4. Detailed Conceptual Explanation

### Containers vs. Virtual Machines

A **virtual machine** (Chapter 13) abstracts physical hardware: each guest runs its own kernel, has virtualized CPU, memory, and devices, and boots a full guest OS. A **container** abstracts the operating system: it shares the host's kernel but isolates its own filesystem, process tree, network, and users via Linux kernel features.

| Aspect | Virtual Machine | Container |
|--------|----------------|-----------|
| Virtualization level | Hardware (hypervisor) | OS-level (kernel namespaces/cgroups) |
| Guest kernel | Yes, separate per VM | No, shares host kernel |
| Startup time | Seconds to minutes | Milliseconds to seconds |
| Disk footprint | GBs (full guest OS) | MBs (application + runtime) |
| Isolation strength | Strong (hardware boundary) | Weaker (kernel boundary) |
| Typical use case | Full OS labs, legacy apps | Microservices, reproducible labs |

Because containers share the host kernel, a container escape—a process breaking out of its isolation to reach the host—is a higher-severity risk than a VM escape in some threat models. Section 9 covers mitigations including non-root execution, read-only filesystems, and dropped capabilities.

### Images, Layers, and the Union File System

A Docker **image** is a read-only template built from a series of **layers**. Each `RUN`, `COPY`, or `ADD` instruction in a Dockerfile creates a new layer. Layers are immutable and content-addressed; identical layers are shared across images, saving disk and bandwidth.

When a container starts, Docker adds a thin **writable container layer** on top of the image layers using a **union file system** (overlay2 by default). Writes made inside the container go to this layer and disappear when the container is removed—unless data is stored in a volume or bind mount (Section 6 and Section 13).

### Registries

A **registry** stores and distributes images. Docker Hub is the public default; organizations run private registries (e.g., Harbor, GitLab Container Registry, Azure Container Registry). Images are named `registry/user/image:tag` (default registry is Docker Hub, default tag is `latest`). Pulling from unverified sources is a supply-chain risk (Section 9).

---

## 5. Technical Architecture

```mermaid
flowchart TD
    subgraph "Host OS (Linux/Windows)"
    A[Docker Client] -->|REST API| B[Docker Daemon dockerd]
    B --> C[Containerd]
    C --> D[runsh/runc Container Runtime]
    end

    subgraph "Image Store"
    E[Image Layers (read-only)]
    F[Union FS / overlay2]
    end

    subgraph "Running Containers"
    G[Container 1: Web App]
    H[Container 2: Database]
    I[Container 3: Tooling]
    end

    subgraph "Registry"
    J[Docker Hub / Private Registry]
    end

    A -->|docker pull| J
    J -->|layers| E
    E --> F
    F --> G
    F --> H
    F --> I
    D --> G
    D --> H
    D --> I

    style A fill:#69f,stroke:#333
    style B fill:#f96,stroke:#333
    style J fill:#9f9,stroke:#333
```

**Figure 14.1:** *Docker Architecture: Client, Daemon, Image Store, Containers, Registry.* Shows the Docker CLI client talking to the daemon over a REST API, the daemon orchestrating containerd and the OCI runtime, image layers stored via the union filesystem, and running containers sharing those layers. The registry (Docker Hub or private) is the source of image layers.

---

## 6. Internal Working Mechanism

### Linux Namespaces and cgroups

Containers rely on two kernel primitives:

- **Namespaces** isolate what a process can see: PID namespace (process tree), Mount namespace (filesystem view), Network namespace (interfaces, IP, ports), UTS namespace (hostname), IPC namespace (System V IPC), User namespace (UID/GID mapping). A container process sees only its own namespace.
- **cgroups** (control groups) limit and account for resource usage: CPU, memory, block I/O, network bandwidth. Docker uses cgroups to enforce container resource limits (e.g., `--memory`, `--cpus`).

On Windows, Docker Desktop runs a lightweight WSL2-based Linux VM that hosts the Linux kernel; Linux containers run inside that VM, sharing its kernel. Windows containers (process isolation) use Windows namespaces and job objects instead, but this book focuses on Linux containers for security research consistency.

### Container Lifecycle

1. **Create**: `docker create` provisions a container from an image but does not start it.
2. **Run**: `docker run` creates and starts in one step.
3. **Pause/Unpause**: cgroups freezer suspends/resumes all processes.
4. **Stop**: Sends SIGTERM, then SIGKILL after a grace period.
5. **Remove**: `docker rm` deletes the container and its writable layer.
6. **Exec**: `docker exec` runs an additional command in a running container.

### Networking

Docker's default network is `bridge`. Containers on the default bridge can reach each other by IP but not by name. User-defined bridge containers resolve each other by container name via Docker's embedded DNS. Port publishing (`-p 8080:80`) maps a host port to a container port, enabling host access to a container service.

### Storage

- **Volumes**: Managed by Docker, stored in Docker's data directory (`/var/lib/docker/volumes` on Linux). Preferred for persistent data.
- **Bind mounts**: Mount a host path into the container. Useful for development but risky if sensitive host paths (`/etc`, `C:\Users`) are mounted.
- **tmpfs mounts**: Temporary storage in RAM, never written to disk.

---

## 7. Important Terminology

- **Container** — A lightweight, isolated user-space instance created from a Docker image; shares the host kernel but has its own filesystem, process tree, and network view. Introduced: Chapter 14.
- **Image** — A read-only template consisting of layered filesystem snapshots used to create containers. Introduced: Chapter 14.
- **Layer** — A read-only filesystem diff created by each Dockerfile instruction; layers are immutable, content-addressed, and shared across images. Introduced: Chapter 14.
- **Union File System** — A filesystem that overlays multiple read-only layers with one writable layer, presenting a single merged view to the container. Introduced: Chapter 14.
- **Registry** — A service that stores and distributes Docker images; Docker Hub is the public default. Introduced: Chapter 14.
- **Dockerfile** — A text file with instructions (`FROM`, `RUN`, `COPY`, etc.) that Docker uses to build an image. Introduced: Chapter 14.
- **Volume** — Docker-managed persistent storage independent of a container's lifecycle; survives container removal. Introduced: Chapter 14.
- **Bind Mount** — Mounts a host directory or file into a container; useful for development but can expose sensitive host paths. Introduced: Chapter 14.
- **Namespace** — A Linux kernel feature that isolates kernel resources (PID, mount, network, UTS, IPC, user) so container processes see a restricted view. Introduced: Chapter 14.
- **cgroups** — Linux kernel control groups that limit, account for, and isolate resource usage (CPU, memory, I/O) of process groups. Introduced: Chapter 14.
- **Non-root user** — Running a container process as a UID other than 0 via the `USER` directive; reduces impact of container escape. Introduced: Chapter 14.
- **Container escape** — A security event where a process breaks out of container isolation to access the host or other containers. Introduced: Chapter 14.
- **Docker Daemon (dockerd)** — The background service that manages images, containers, networks, and volumes; exposes a REST API used by the Docker CLI. Introduced: Chapter 14.
- **Port publishing** — Mapping a host port to a container port (`-p hostPort:containerPort`) to expose a container service to the host. Introduced: Chapter 14.

---

## 8. Relevant Protocols and Standards

- **OCI Image Specification**: Open Container Initiative standard for container image format and filesystem layers.
- **OCI Runtime Specification**: Standard for how container runtimes (runc, crun, youki) spawn and manage containers.
- **Dockerfile Reference**: Docker's specification for image build instructions (FROM, RUN, COPY, CMD, ENTRYPOINT, etc.).
- **Docker Engine API**: REST API between the Docker CLI and dockerd.
- **CIS Docker Benchmark**: Prescriptive configuration guidance for Docker security (used as reference in Chapters 50 and 66).
- **Docker Documentation (docs.docker.com)**: Authoritative user guide and command reference for Docker Engine, Desktop, and Compose.

---

## 9. Security Implications

### Container Escape

The container boundary is a kernel boundary, not a hardware boundary. A vulnerability in the container runtime, kernel, or container configuration can allow a process to reach the host filesystem or execute code on the host. Key mitigations:

- **Run as non-root**: Use `USER` in the Dockerfile so the container process is not UID 0 inside the container.
- **Drop Linux capabilities**: `--cap-drop ALL` then add only what is needed (e.g., `--cap-add NET_BIND_SERVICE`).
- **Read-only root filesystem**: `--read-only` plus a tmpfs or volume for writable paths.
- **Resource limits**: `--memory`, `--cpus`, `--pids-limit` to prevent resource exhaustion.
- **User namespaces**: Map container root to a non-privileged host UID (`--userns-remap`).
- **Seccomp/AppArmor profiles**: Docker applies default profiles; customize to restrict syscalls.

### Image Supply Chain

Images from public registries may contain outdated packages, known vulnerabilities, or malicious content. Defensive practices:

- Pin image digests rather than tags: `docker pull nginx@sha256:abc123...`
- Use minimal base images (e.g., `alpine`, `distroless`, `debian:slim`) to reduce attack surface.
- Scan images before deployment (Chapter 58 Trivy; previewed here).
- Do not store secrets in images via `ENV` or `ARG`; use Docker secrets, environment injection at runtime, or a secrets manager.

### Network Exposure

Containers publishing ports (`-p`) are reachable from the host and, depending on host firewall rules, the LAN. For lab work, keep containers on user-defined networks without port publishing, or publish only to localhost (`-p 127.0.0.1:8080:80`).

### Volume and Bind Mount Risks

Mounting sensitive host paths (e.g., `/var/run/docker.sock`, `/etc`, `C:\Users`) into a container gives the container access to those paths. A compromised container with the Docker socket mounted can effectively control the host. Mount only what is needed, and prefer named volumes over bind mounts for production data.

---

## 10. Real-World Industry Context

- **Microservices**: Applications decomposed into small services, each in its own container, communicating over HTTP/gRPC. Containers enable independent deployment and scaling.
- **CI/CD pipelines**: Build, test, and scan container images in automated pipelines before deployment (Chapter 51).
- **Orchestration**: Kubernetes and Docker Swarm manage container scheduling, scaling, and networking across clusters (Chapter 50).
- **DevSecOps**: Security integrated into the container lifecycle—image scanning in build, runtime policy enforcement, signed images (content trust).
- **Bug bounty research**: Disposable containers let researchers spin up a vulnerable app (e.g., OWASP Juice Shop) for testing, then destroy it, leaving no residual state on the host.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
flowchart TD
    subgraph "Virtual Machine"
    A[Guest OS Kernel] --> B[Guest User Space]
    B --> C[App]
    D[Hypervisor] -->|virtualized hardware| A
    style D fill:#f96,stroke:#333
    end

    subgraph "Container"
    E[Host Kernel (shared)] --> F[Container User Space]
    F --> G[App]
    H[Container Runtime] -->|namespaces + cgroups| F
    style H fill:#69f,stroke:#333
    end

    style A fill:#ff9,stroke:#333
    style E fill:#9f9,stroke:#333
```

**Figure 14.2:** *Container vs. Virtual Machine.* Left: each VM runs its own guest kernel on virtualized hardware provided by a hypervisor. Right: containers share the host kernel, isolated by namespaces and cgroups managed by the container runtime. Containers start faster and use less disk and memory than VMs but share the kernel attack surface.

---

## 12. Source-Code Examples Where Appropriate


### Example 14.1: Hardened Dockerfile for a Local Web App Lab

```dockerfile
# Dockerfile: Secure base image for a local web application lab
# Build: docker build -t secure-web-lab .
# Run:   docker run -d --name web-lab --read-only --tmpfs /tmp \
#          --cap-drop ALL --user appuser -p 127.0.0.1:8080:8080 secure-web-lab

FROM python:3.11-slim@sha256:example-digest-placeholder

# Create non-root user and group
RUN groupadd -r appuser && useradd -r -g appuser -s /sbin/nologin appuser

WORKDIR /app

# Copy only application code, no secrets
COPY app.py requirements.txt ./

# Install dependencies as root, then switch user
RUN pip install --no-cache-dir -r requirements.txt

# Drop privileges for runtime
USER appuser

EXPOSE 8080

CMD ["python", "app.py"]
```

**Why this is defensive**: minimal base image (`python:3.11-slim`), pinned digest (replace placeholder with a real digest), non-root user (`USER appuser`), no secrets in the image, read-only root filesystem with tmpfs for `/tmp`, dropped capabilities at runtime.

### Example 14.2: docker-compose.yml with Security Contexts

```yaml
# docker-compose.yml: Multi-container lab with defensive defaults
version: "3.8"

services:
  web:
    image: nginx:1.27-alpine@sha256:example-digest-placeholder
    user: "1000:1000"
    read_only: true
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE
    tmpfs:
      - /tmp:noexec,nosuid,size=10m
    volumes:
      - web-cache:/var/cache/nginx
    ports:
      - "127.0.0.1:8080:8080"
    networks:
      - lab-net
    pids_limit: 50
    mem_limit: 256m

  db:
    image: postgres:16-alpine@sha256:example-digest-placeholder
    user: "999:999"
    read_only: true
    cap_drop:
      - ALL
    volumes:
      - db-data:/var/lib/postgresql/data
    networks:
      - lab-net
    environment:
      POSTGRES_DB: labdb
      # Password injected at runtime via Docker secret or env file, never hardcoded
    pids_limit: 50
    mem_limit: 512m

networks:
  lab-net:
    driver: bridge

volumes:
  web-cache:
  db-data:
```

**Why this is defensive**: both services run as non-root, read-only root filesystems, dropped capabilities, resource limits (`pids_limit`, `mem_limit`), port bound to localhost only (`127.0.0.1`), isolated user-defined network, named volumes for data, secrets not hardcoded.

---

## 13. Defensive Tool Installation and Configuration

### Kali Linux — Docker Engine (apt)

```bash
# Update package index
sudo apt update

# Install prerequisites
sudo apt install -y ca-certificates curl gnupg

# Add Docker's official GPG key
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg | \
    sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Set up the repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/debian \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Add current user to docker group (avoids sudo for docker commands)
sudo usermod -aG docker $USER
# Log out and back in for group membership to take effect

# Enable and start Docker
sudo systemctl enable --now docker

# Verify
docker --version
docker run hello-world
# Expected: pulls hello-world image and prints a confirmation message

# Cleanup after verification
docker rm -f $(docker ps -aq) 2>/dev/null || true
docker rmi hello-world 2>/dev/null || true
```

**Notes**:
- The `docker` group grants privileges equivalent to root (group members can start containers with host mounts). Add only trusted users.
- Kali rolling may require `apt full-upgrade` before installing Docker to satisfy dependencies.

### Windows — Docker Desktop (WSL2 Backend)

```powershell
# Prerequisites: WSL2 installed and enabled (Chapter 12)
wsl --install
wsl --set-default-version 2
# Restart if prompted

# Install Docker Desktop via winget
winget install -e --id Docker.DockerDesktop

# After installation, start Docker Desktop from Start Menu or:
"C:\Program Files\Docker\Docker\Docker Desktop.exe"

# Verify Docker CLI in PowerShell
docker --version
docker run hello-world
# Expected: pulls hello-world image and prints a confirmation message

# Cleanup after verification
docker rm -f $(docker ps -aq) 2>$null
docker rmi hello-world 2>$null
```

**Notes**:
- Docker Desktop on Windows defaults to the WSL2 backend; ensure WSL2 is installed first (Chapter 12).
- Docker Desktop includes Docker Engine, CLI, Compose, and Buildx.
- Resource settings (CPU, memory, disk) are adjustable in Docker Desktop > Settings > Resources.

### Verify Dual-OS Operation

```bash
# Kali: Verify Docker daemon is running
sudo systemctl is-active docker
docker info | grep -E '(Server Version|Storage Driver|Cgroup Driver)'

# Windows PowerShell: Verify Docker Desktop
docker info | Select-String 'Server Version|Storage Driver|OS/Arch'
docker context ls
```

---

## 14. Safe Practical Exercises

All exercises use local containers only. No container is exposed to the public internet or a production network.

### Exercise 14.1: Pull and Run a Local Container

1. Pull the `alpine` image: `docker pull alpine:3.20`
2. List images: `docker images`
3. Run a temporary container: `docker run --rm alpine:3.20 echo "Container works"`
4. Run an interactive container: `docker run -it --rm alpine:3.20 sh`
5. Inside the container, inspect isolation: `cat /proc/1/cgroup | head -5` and `ip addr show`
6. Exit: `exit`
7. Confirm the container is gone: `docker ps -a` (should be empty)

### Exercise 14.2: Build and Run a Hardened Image

1. Save Example 14.1's Dockerfile to a local directory with a minimal `app.py` and `requirements.txt`.
2. Build: `docker build -t secure-web-lab .`
3. Run with defensive flags: `docker run -d --name web-lab --read-only --tmpfs /tmp --cap-drop ALL --user appuser -p 127.0.0.1:8080:8080 secure-web-lab`
4. Verify: `curl http://127.0.0.1:8080` returns the app response.
5. Inspect the container: `docker inspect web-lab | grep -E 'User|ReadonlyRootfs|CapDrop'`
6. Stop and remove: `docker stop web-lab && docker rm web-lab`

### Exercise 14.3: Container Networking and Named Volumes

1. Create a user-defined network: `docker network create lab-net`
2. Run two containers on the network:
   - `docker run -d --name db --network lab-net -e POSTGRES_DB=lab postgres:16-alpine`
   - `docker run -d --name web --network lab-net -p 127.0.0.1:8081:80 nginx:1.27-alpine`
3. Verify name resolution: `docker exec web ping -c 2 db` (containers resolve by name).
4. Verify port bound to localhost only: `ss -tlnp | grep 8081` shows `127.0.0.1:8081`.
5. Create a named volume: `docker volume create lab-data`
6. Run a container using the volume: `docker run -d --name vol-test -v lab-data:/data alpine:3.20 sh -c "echo test > /data/file && sleep 30"`
7. Remove the container; data persists: `docker rm -f vol-test`, then `docker run --rm -v lab-data:/data alpine:3.20 cat /data/file` returns `test`.
8. Cleanup: `docker rm -f db web vol-test`, `docker network rm lab-net`, `docker volume rm lab-data`

### Exercise 14.4: Non-root User Verification

1. Build two images from Dockerfiles that differ only in `USER`: one with `USER root`, one with `USER 1000`.
2. Run both: `docker run --rm --name root-test root-image id` and `docker run --rm --name nonroot-test nonroot-image id`.
3. Observe: root-test shows `uid=0(root)`, nonroot-test shows `uid=1000`.
4. Attempt a privileged operation in each (e.g., writing to `/etc`): observe root-test may succeed, nonroot-test fails.
5. Cleanup: `docker rmi root-image nonroot-image`

---

## 15. Expected Results

- **Exercise 14.1**: `docker pull` downloads image layers; `docker run --rm` starts and stops without leaving containers; `docker ps -a` is empty after exit.
- **Exercise 14.2**: Build succeeds; container runs on `127.0.0.1:8080`; `docker inspect` confirms non-root user, read-only rootfs, and dropped capabilities.
- **Exercise 14.3**: Containers on `lab-net` resolve each other by name; port `8081` is bound to localhost only; named volume data survives container removal.
- **Exercise 14.4**: `id` output confirms UID 0 vs UID 1000; non-root container cannot write to protected host paths like `/etc`.

---

## 16. Common Mistakes

- **Running containers as root**: A compromised root container has full UID 0 inside the container; use `USER` and `--user` to reduce impact.
- **Hardcoding secrets in Dockerfiles**: `ENV` and `ARG` values are baked into image layers and visible via `docker inspect` and `docker history`; inject secrets at runtime instead.
- **Using `latest` without a digest**: Tags are mutable; `latest` today may differ from `latest` tomorrow. Pin by digest (`@sha256:...`) for reproducibility.
- **Mounting the Docker socket (`/var/run/docker.sock`)**: A container with socket access can control the host Docker daemon; avoid in lab containers unless absolutely required.
- **Mounting sensitive host paths**: Bind-mounting `/etc`, `C:\Users`, or similar exposes host data to the container; use named volumes instead.
- **Publishing ports to all interfaces**: `-p 8080:80` binds to `0.0.0.0`, reachable from the LAN; use `-p 127.0.0.1:8080:80` for localhost-only access.
- **Forgetting cleanup**: Stopped containers and unused images consume disk; run `docker system prune` periodically in lab environments.

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `docker: Cannot connect to the Docker daemon` | Docker service not running or user lacks permission | Start Docker (`sudo systemctl start docker` on Kali; start Docker Desktop on Windows); add user to `docker` group and re-log |
| `permission denied while trying to connect to the Docker daemon socket` | User not in `docker` group | `sudo usermod -aG docker $USER`, then log out and back in (Kali); on Windows, ensure Docker Desktop is running |
| `image not found` / `pull access denied` | Image name or tag typo, or private registry auth required | Verify image name/tag; `docker login` to private registry; use full `registry/user/image:tag` |
| `container cannot bind to port` | Port already in use on host | Choose a different host port (`-p 127.0.0.1:9090:80`) or stop the conflicting service |
| `container exits immediately` | Main process (ENTRYPOINT/CMD) finishes or crashes | Check logs: `docker logs <container>`; run interactively (`docker run -it ... sh`) to debug |
| `cannot mount volume` / bind mount path not found | Host path does not exist or permissions wrong | Create the host path; ensure container user has access; prefer named volumes |
| `Docker Desktop will not start` | WSL2 not installed or not set as default | Run `wsl --install` and `wsl --set-default-version 2`; restart; check Docker Desktop settings |

---

## 18. Defensive Implementation

- **Base Image Policy**: Use official, minimal base images (e.g., `python:slim`, `nginx:alpine`, `distroless`). Pin by digest, not just tag.
- **Non-root by Default**: Every Dockerfile in the lab creates a non-root user and uses `USER` before `CMD`/`ENTRYPOINT`.
- **Capability Dropping**: Run containers with `--cap-drop ALL` and add only required capabilities.
- **Read-Only Root Filesystem**: `--read-only` with named volumes or tmpfs for writable paths; prevents in-container persistence.
- **Resource Limits**: `--memory`, `--cpus`, `--pids-limit` on every container to prevent denial-of-service via resource exhaustion.
- **Network Isolation**: Lab containers on user-defined bridge networks; ports published to `127.0.0.1` only unless LAN access is explicitly required.
- **Image Scanning Integration**: Scan images with Trivy (Chapter 58) before use; rebuild from patched base images on new vulnerability disclosures.
- **Registry Allowlist**: Configure Docker daemon to allow only trusted registries (private registry or Docker Hub official images).

---

## 19. Remediation Techniques

If a container or image is found to be vulnerable or compromised:

1. **Stop and Remove**: `docker stop <container> && docker rm <container>`. The writable layer is discarded; no state persists unless volumes were used.
2. **Preserve Evidence (Optional)**: Before removal, export filesystem or logs: `docker cp <container>:/path/to/evidence ./evidence/` or `docker logs <container> > container.log`.
3. **Rebuild from Clean Image**: Pull a patched base image, rebuild the Dockerfile, redeploy. Do not attempt to patch a running container—containers are immutable; rebuild instead of patching.
4. **Rotate Credentials**: If the container had access to secrets, API keys, or databases, rotate those credentials immediately.
5. **Scan and Update**: Re-scan the rebuilt image (Trivy, Chapter 58); update base image digest to the latest patched version.
6. **Host Check**: If the container had Docker socket access or sensitive bind mounts, review host logs and audit for container escape indicators (unexpected host processes, modified host files).

---

## 20. Security Verification

```bash
# Kali / Linux: Verify Docker daemon and container hardening
docker info | grep -E '(Server Version|Storage Driver|Cgroup Driver|Security Options)'
docker ps -a --format 'table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Image}}'
docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}'
# Inspect a running container for non-root, read-only, capabilities:
docker inspect --format='{{.Config.User}} {{.HostConfig.ReadonlyRootfs}} {{.HostConfig.CapDrop}}' <container>
```

```powershell
# Windows PowerShell: Verify Docker Desktop operation
docker info | Select-String 'Server Version|Storage Driver|OS/Arch|Security Options'
docker ps -a | Format-Table ID, Names, Status, Image -AutoSize
docker images | Format-Table Repository, Tag, ID -AutoSize
docker inspect --format='{{.Config.User}} {{.HostConfig.ReadonlyRootfs}} {{.HostConfig.CapDrop}}' <container>
```

```bash
# Cross-platform: Image scan preview (Trivy, Chapter 58)
# trivy image nginx:1.27-alpine   # install Trivy per Chapter 58 before use
# Review: CVE list, severity, fixed versions; rebuild from patched base if findings exceed policy
```

**Verification checklist**:
- [ ] Docker daemon running (`docker info` succeeds).
- [ ] Containers run as non-root (`docker inspect` shows non-empty `Config.User`).
- [ ] Read-only rootfs enabled where applicable (`HostConfig.ReadonlyRootfs` true).
- [ ] Capabilities dropped (`HostConfig.CapDrop` includes `ALL`).
- [ ] Ports bound to localhost only (`127.0.0.1` in port bindings).
- [ ] Unused containers/images pruned (`docker system prune` run periodically).

---

## 21. Chapter Summary

This chapter introduced Docker and container fundamentals for security research. Containers use OS-level virtualization—sharing the host kernel while isolating user space via Linux namespaces and cgroups—making them lighter and faster than virtual machines but sharing the kernel attack surface. We covered Docker architecture (client, daemon, containerd, OCI runtime, image store, registry), image layers and the union filesystem, container lifecycle and networking, storage (volumes, bind mounts, tmpfs), and Dockerfile construction with defensive patterns (non-root user, minimal base image, pinned digests, read-only rootfs, dropped capabilities, resource limits, localhost-only port publishing). Dual-OS installation instructions cover Docker Engine on Kali Linux (apt) and Docker Desktop on Windows (WSL2 backend). Safe exercises use local containers only, never exposed to public networks, reinforcing image building, networking, volumes, and non-root verification. Image scanning is introduced as a defensive concept, previewing Chapter 58 (Trivy).

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the fundamental difference between a container and a virtual machine?**  
   *Answer*: A VM virtualizes hardware and runs a separate guest kernel per instance (stronger isolation, heavier weight). A container uses OS-level virtualization, sharing the host kernel while isolating user space via namespaces and cgroups (lighter weight, faster startup, shared kernel attack surface).

2. **Q: Why should containers not run as root (UID 0)?**  
   *Answer*: If a container process is compromised while running as root inside the container, it has UID 0 privileges within the container namespace. Combined with a container escape vulnerability, this increases the risk of reaching the host. Running as a non-root user limits the impact of in-container compromise.

3. **Q: What is the difference between a Docker image layer and a container's writable layer?**  
   *Answer*: Image layers are read-only and immutable, shared across images. The writable container layer is added on top when a container starts; writes go there and are discarded when the container is removed unless stored in a volume or bind mount.

4. **Q: Why pin images by digest (`@sha256:...`) rather than by tag (`:latest`)?**  
   *Answer*: Tags are mutable and can be retagged to point to a different image. Digests are content-addressed and immutable, guaranteeing the exact same image bytes every time—critical for reproducible builds and supply-chain integrity.

5. **Q: What is the risk of mounting `/var/run/docker.sock` into a container?**  
   *Answer*: The Docker socket is the local API to the Docker daemon. A container with socket access can start, stop, and configure containers on the host, including mounting host paths—effectively granting host control. Avoid mounting the socket unless absolutely required.

6. **Q: How does a user-defined bridge network differ from the default bridge network?**  
   *Answer*: Containers on the default bridge can reach each other by IP but not by name. Containers on a user-defined bridge network resolve each other by container name via Docker's embedded DNS, enabling service discovery without hardcoded IPs.

---

## 23. Practical Assignments

1. **Assignment 14.1**: Build a disposable local lab using two containers (a web app and a database) on a user-defined network, both running as non-root with read-only rootfs and dropped capabilities. Publish ports to localhost only. Document the Dockerfile, docker-compose.yml, network topology, and security verification (inspect output confirming user, read-only fs, capabilities). Destroy the lab after testing and confirm no state persists.

2. **Assignment 14.2**: Create a Dockerfile for a minimal security tool container (e.g., Python with `requests`, `jq`, `curl`). Use a slim base image, non-root user, pinned digest, and read-only rootfs. Build the image, scan it conceptually for unnecessary packages, and write a short verification script confirming: (a) non-root user, (b) only intended packages installed, (c) no secrets in image layers (`docker history`).

---

## 24. References

- Docker Documentation. *Docker Engine Overview*. https://docs.docker.com/engine/
- Docker Documentation. *Dockerfile Reference*. https://docs.docker.com/reference/dockerfile/
- Docker Documentation. *Use volumes*. https://docs.docker.com/storage/volumes/
- Docker Documentation. *Docker Desktop for Windows*. https://docs.docker.com/desktop/install/windows-install/
- Docker Documentation. *Install Docker Engine on Debian*. https://docs.docker.com/engine/install/debian/
- Open Container Initiative (OCI). *Image Specification*. https://github.com/opencontainers/image-spec
- Open Container Initiative (OCI). *Runtime Specification*. https://github.com/opencontainers/runtime-spec
- Center for Internet Security (CIS). *CIS Docker Benchmark*. https://www.cisecurity.org/benchmark/docker/