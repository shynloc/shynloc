# GitHub Profile Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Publish a bilingual, ACKS-branded GitHub profile README for `shynloc` that combines a restrained portfolio with useful public developer statistics.

**Architecture:** A public special repository named `shynloc/shynloc` supplies the profile README. The root `README.md` contains the information hierarchy and external links, while a self-contained SVG in `assets/` supplies the responsive brand header without JavaScript or a build step.

**Tech Stack:** GitHub Flavored Markdown, SVG, Shields.io badges, public GitHub statistics cards, Git, GitHub CLI.

---

### Task 1: Add the brand header

**Files:**
- Create: `assets/profile-header.svg`

**Step 1: Build the SVG**

Create a 1200 x 360 responsive banner using the approved white ACKS symbol on a pure-black field. Preserve the canonical symbol geometry, use `Tao Jin / shynloc` as the primary title, and use the approved `AI · Creative · Knowledge · Service` expansion.

**Step 2: Validate the SVG**

Run:

```powershell
[xml](Get-Content -Raw assets/profile-header.svg) | Out-Null
```

Expected: command exits successfully without XML parsing errors.

**Step 3: Commit**

```powershell
git add assets/profile-header.svg
git commit -m "feat: add ACKS profile header"
```

### Task 2: Build the profile README

**Files:**
- Create: `README.md`

**Step 1: Add the content structure**

Add the local header image, bilingual positioning, current focus, selected products, working principles, compact technology badges, two public statistics cards, and contact links. Keep the brand narrative primary and the data widgets secondary.

**Step 2: Check content invariants**

Run:

```powershell
$readme = Get-Content -Raw README.md
@(
  'assets/profile-header.svg',
  'AI · Creative · Knowledge · Service',
  'ACKS-Office-Suite-Simplify',
  'ACKS-Watermarker',
  'MiMo-Audio-Studio',
  'https://jintao.co.uk'
) | ForEach-Object { if (-not $readme.Contains($_)) { throw "Missing: $_" } }
```

Expected: command exits successfully with no missing-content errors.

**Step 3: Check for accidental sensitive material**

Run:

```powershell
rg -n "(BEGIN (RSA|OPENSSH|EC) PRIVATE KEY|gh[opsu]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})" README.md assets
```

Expected: no matches.

**Step 4: Commit**

```powershell
git add README.md
git commit -m "feat: publish branded GitHub profile"
```

### Task 3: Publish and verify

**Files:**
- Include: `docs/plans/2026-09-01-github-profile.md`

**Step 1: Commit the implementation record**

```powershell
git add docs/plans/2026-09-01-github-profile.md
git commit -m "docs: record profile implementation plan"
```

**Step 2: Create and push the special repository**

```powershell
gh repo create shynloc/shynloc --public --source . --remote origin --push --description "GitHub profile for shynloc"
```

Expected: GitHub creates `https://github.com/shynloc/shynloc` and pushes `main`.

**Step 3: Verify repository and profile rendering inputs**

Run:

```powershell
gh repo view shynloc/shynloc --json nameWithOwner,visibility,defaultBranchRef,url
gh api repos/shynloc/shynloc/contents/README.md --jq '.name + " " + .path'
gh api repos/shynloc/shynloc/contents/assets/profile-header.svg --jq '.name + " " + .path'
```

Expected: repository is `PUBLIC`, default branch is `main`, and both files are returned.

**Step 4: Inspect the public profile**

Open `https://github.com/shynloc/` and confirm the custom README appears above pinned repositories, the banner loads, links resolve, and the layout remains readable.
