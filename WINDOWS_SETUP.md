# Windows Setup Guide for Xenoblade GBA Homebrew

This guide explains how to set up the Game Boy Advance development environment on Windows.

## Prerequisites

### 1. Install devkitPro (ARM Toolchain)

**Option A: Using the Automated Installer**

1. Download the devkitPro installer from: https://devkitpro.org/wiki/devkitARM_Installation
2. Run the installer and select:
   - `devkitARM` (for GBA development)
   - `gcc` (C compiler)
   - `gdb` (debugger - optional)
3. Note the installation path (usually `C:\devkitPro\`)

**Option B: Manual Installation**

1. Open PowerShell as Administrator
2. Download and install pacman package manager:
   ```powershell
   # Create directory
   New-Item -ItemType Directory -Force -Path "C:\devkitPro"
   Set-Location C:\devkitPro
   # Download pacman
   Invoke-WebRequest -Uri "https://github.com/devkitPro/pacman/releases/latest/download/devkitarm-pacman.zip" -OutFile "pacman.zip"
   # Extract (you may need to unzip manually)
   ```

### 2. Set Environment Variables

Add devkitARM to your system PATH:
1. Open System Properties → Advanced → Environment Variables
2. Edit `Path` and add: `C:\devkitPro\devkitARM\bin`
3. Set environment variable (optional but recommended):
   - Name: `DEVKITARM`
   - Value: `C:\devkitPro\devkitARM`

### 3. Install mGBA Emulator

```powershell
# Using winget
winget install JeffreyPfau.mGBA

# Or download from: https://mgba.io/
```

## Building the Project

### Method 1: Using Command Prompt (CMD)

```cmd
cd C:\Users\david\Desktop\XenobladeGBA
make
```

### Method 2: Using PowerShell

```powershell
cd C:\Users\david\Desktop\XenobladeGBA
# Use mingw32-make if available, or:
& "C:\Program Files\Git\usr\bin\make.exe"  # If Git Bash is installed
```

### Method 3: Using Git Bash

1. Install Git for Windows: https://git-scm.com/download/win
2. Open Git Bash from the project directory
3. Run:
```bash
make
```

## Alternative: Use WSL (Windows Subsystem for Linux)

If you have WSL installed:

1. Install Ubuntu from Microsoft Store
2. Open Ubuntu and run:
```bash
# Install dependencies
sudo apt update
sudo apt install -y mingw-w64 gcc-arm-none-eabi make python3-pip python3-pil \
    libctemplate0-dev libfreetype6-dev libssl-dev

# Set up environment
export DEVKITARM=/usr
# Or install devkitPro on WSL
sudo apt install -y devkitpro-pkgbuild-helpers
```

## Environment Variables for Custom Paths

If your toolchain is installed elsewhere, set environment variables:

**PowerShell:**
```powershell
$env:DEVKITARM = "C:\custom\path\to\devkitARM"
make
```

**Command Prompt:**
```cmd
set DEVKITARM=C:\custom\path\to\devkitARM
make
```

## Quick Start (Pre-built Toolchain)

If you need a quick solution, you can use a pre-built toolchain:

1. Download from: https://github.com/ArmDeveloperRelings/arm-gnu-toolchain/releases
2. Extract to `C:\arm-gnu-toolchain`
3. Update Makefile paths:
   ```makefile
   TOOLCHAIN_PREFIX := C:/arm-gnu-toolchain
   TOOLCHAIN_BIN := C:/arm-gnu-toolchain/bin
   ```

## Troubleshooting

### Error: `make: command not found`
- Install MinGW Make: `choco install make` or use Git Bash

### Error: `arm-none-eabi-gcc: command not found`
- Ensure the ARM toolchain is installed
- Check PATH includes the bin directory

### Error: `Makefile:51: *** missing separator`
- Use a Unix-compatible make (Git Bash, MinGW make, or WSL)
- Don't use Windows CMD default make

## Already Built Files

The project already contains built files:
- `xenoblade.gba` - Ready to run in mGBA
- `xenoblade.elf` - Executable for debugging

You can run the existing ROM directly:
```powershell
# Correct way to run on Windows
& "C:\Program Files\mGBA\mGBA.exe" "xenoblade.gba"
```