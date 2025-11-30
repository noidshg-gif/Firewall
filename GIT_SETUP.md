# Git Setup Instructions

After installing Git, follow these steps:

## Step 1: Restart your terminal
Close and reopen your terminal/PowerShell so Git is recognized.

## Step 2: Initialize Git
```bash
git init
```

## Step 3: Add all files (except those in .gitignore)
```bash
git add .
```

## Step 4: Make your first commit
```bash
git commit -m "Initial commit - Django website"
```

## How to use Git going forward:

### To save your changes:
```bash
git add .
git commit -m "Description of what you changed"
```

### To see what files changed:
```bash
git status
```

### To see the history of changes:
```bash
git log
```

### To revert a file to the last commit:
```bash
git checkout -- filename.html
```

### To revert all changes:
```bash
git checkout -- .
```

## Example workflow:
1. Make changes to your HTML file
2. Save the file
3. Run: `git add .`
4. Run: `git commit -m "Updated homepage"`
5. If you want to undo: `git checkout -- home/templates/home/index.html`

