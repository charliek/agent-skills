# Deploy Build Workflow Setup

`/deploy-build` expects a GitHub Actions workflow triggered on `v*` tag pushes that builds and pushes container images (or runs your deployment pipeline).

## GitHub Actions Workflow

Create `.github/workflows/release.yaml` (or `release.yml`):

```yaml
name: Release

on:
  push:
    tags: ['v*']

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      # Add your lint/test steps here

  build-and-push:
    needs: [check]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      # Authenticate to your container registry (example: Artifact Registry)
      - name: Authenticate to Registry
        uses: google-github-actions/auth@v3
        with:
          credentials_json: ${{ secrets.REGISTRY_CREDENTIALS_JSON }}

      - name: Configure Docker
        run: gcloud auth configure-docker <region>-docker.pkg.dev

      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: <region>-docker.pkg.dev/<project>/<repo>/<image>
          tags: |
            type=raw,value={{date 'YYYY.MM.DD'}}-{{sha}}
            type=ref,event=tag

      - name: Build and push
        uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
          platforms: linux/amd64
```

`type=ref,event=tag` produces an image tag matching the git tag (e.g., `v2026.04.12`), while the date+SHA tag gives an immutable rollback reference. Adapt registry authentication and image naming for Artifact Registry, AWS ECR, GHCR, or Docker Hub.

## `CHANGELOG.md`

Optional — `/deploy-build` creates `CHANGELOG.md` if it does not exist, or prepends new entries beneath the top-level heading.
