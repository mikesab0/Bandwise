"""Upload the app to a Hugging Face Space (Docker SDK).

The GitHub README stays clean; the Space gets the same README with the YAML header Spaces require.
Only code and docs are uploaded: no spectra, no build/ or .cache/ (CLAUDE.md rule 6). The Space downloads the open
data and trains while its image builds.

Usage: HF_SPACE=user/spectraiq python deploy/push_space.py   (uses HF_TOKEN or your `hf auth login` token)
"""
import os, sys, tempfile, shutil
from pathlib import Path
from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parent.parent
SPACE = os.environ.get("HF_SPACE") or (sys.argv[1] if len(sys.argv) > 1 else None)
if not SPACE: sys.exit("Set HF_SPACE=user/name")

HEADER = """---
title: SpectraIQ
emoji: 🔬
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: true
license: mit
short_description: FTIR polymer ID that shows its evidence and says not sure
---

"""
IGNORE = [".git/*", ".venv/*", ".cache/*", "build/*", "__pycache__/*", "*/__pycache__/*", "*.pyc", ".pytest_cache/*",
          "app_old.py", "private/*", "*.spa", "*.SPA", "*.spc", ".github/*", "deploy/*", "claude-project/*", "start.sh",
          # personal planning docs stay in the private GitHub repo
          "docs/outreach.md", "docs/DAILY_30.md", "docs/NIGHTLY_AGENT.md", "docs/NIGHTLY_QUEUE.md", "docs/LEARNING_PATH.md",
          "docs/findings/*"]

api = HfApi(token=os.environ.get("HF_TOKEN"))
api.create_repo(SPACE, repo_type="space", space_sdk="docker", exist_ok=True, private=False)
with tempfile.TemporaryDirectory() as t:
    readme = Path(t) / "README.md"
    readme.write_text(HEADER + (ROOT / "README.md").read_text())
    api.upload_folder(repo_id=SPACE, repo_type="space", folder_path=str(ROOT), ignore_patterns=IGNORE,
                      commit_message="Deploy from GitHub main")
    api.upload_file(repo_id=SPACE, repo_type="space", path_or_fileobj=str(readme), path_in_repo="README.md",
                    commit_message="Space README header")
print(f"Deployed: https://huggingface.co/spaces/{SPACE}")
