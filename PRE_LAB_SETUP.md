# Lab 7 Pre Lab Setup

Complete this checklist before the scheduled lab. You will not need internet access, downloads, or external accounts during the lab if every check below succeeds.

## 1 Install Python and an editor

Install Python 3.10 or later. Install Visual Studio Code and its Python extension if you intend to use VS Code. Restart your terminal after installing Python, then confirm:

```powershell
python --version
```

## 2 Extract this package

Extract `Lab7_Student_PreLab_Package.zip` to a local folder with a short path, for example `C:\Labs\Lab7`. Do not place it in a cloud-synchronised folder while working. Confirm that `data\raw\IMDB Dataset.csv` exists; it is supplied in the package and must not be downloaded separately.

## 3 Create the virtual environment and install packages

Open PowerShell in the extracted lab folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the same PowerShell window and repeat the activation command:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## 4 Verify before class

With the environment activated, run:

```powershell
python pre_lab_check.py
python -m unittest discover -s tests -v
```

All tests must pass. If they do not, resolve the issue before the lab. Bring a device with the extracted folder and its completed `.venv` directory. During class, begin by reading `student\Lab 7 Secure Data Preprocessing Handout.docx`.
