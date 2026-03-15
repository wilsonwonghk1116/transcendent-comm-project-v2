# transcendent-comm-project-v2

## How to Upload Your Entire Local Project to This Repository in One Go

Follow these steps to upload all your local project files (including all subfolders and files) to this GitHub repository.

---

### Prerequisites

- [Git](https://git-scm.com/downloads) installed on your computer
- A [GitHub account](https://github.com/) with access to this repository

---

### Option 1 — Automated Script (Easiest)

A helper script `upload.sh` is included in this repository. Simply:

1. **Copy** `upload.sh` into the root of your local project folder.
2. Open a terminal and `cd` into your project folder.
3. Run the script:

   ```bash
   bash upload.sh
   ```

The script will initialise Git (if needed), add every file, commit them, and push everything to this repository in one command.

---

### Option 2 — Manual Steps

If you prefer to run the commands yourself, open a terminal, `cd` into your project folder, and run the following commands **one by one**:

```bash
# 1. Initialise a git repository (skip if you already have one)
git init

# 2. Connect your local folder to this GitHub repository
git remote add origin https://github.com/wilsonwonghk1116/transcendent-comm-project-v2.git

# 3. (Recommended) Create a .gitignore to exclude sensitive or generated files
#    e.g. echo ".env" >> .gitignore

# 4. Stage ALL files (including every subfolder and file inside them)
git add .

# 5. Create your first commit
git commit -m "Initial upload: add entire project"

# 6. Push everything to GitHub
git push -u origin main
```

> **Note:** If your default branch is called `master` instead of `main`, replace `main` with `master` in the last command.

---

### Troubleshooting

| Problem | Solution |
|---------|----------|
| `remote origin already exists` | Run `git remote set-url origin https://github.com/wilsonwonghk1116/transcendent-comm-project-v2.git` instead of `git remote add` |
| `rejected – non-fast-forward` | The remote has commits your local copy doesn't. Run `git pull origin main` first, then push again. |
| Large files rejected | Add large/generated files to `.gitignore` before running `git add .` |
| Asked for password | [Set up a Personal Access Token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) or [SSH key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh) |
