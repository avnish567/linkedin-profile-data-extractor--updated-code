# LinkedIn Profile Extractor

Enrich LinkedIn profile URLs from an Excel or CSV spreadsheet using the People Data Labs (PDL) Person Enrichment API. Each matching record is saved as a profile JSON file. The CLI and GUI use the same API workflow.

## 1. Open the GitHub project in VS Code on Windows

1. Install Python 3.13, VS Code, and Microsoft's **Python** extension for VS Code. [Python for Windows](https://www.python.org/downloads/windows/) · [VS Code](https://code.visualstudio.com/download) · [Python extension](https://marketplace.visualstudio.com/items?itemName=ms-python.python)
2. On the GitHub repository page, select **Code → Download ZIP**, then extract the ZIP. If you already use Git, you can clone the repository instead. [GitHub download guide](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)
3. In VS Code, select **File → Open Folder**. Choose the extracted or cloned folder containing `run.bat`, `pyproject.toml`, and `src`.
4. Select **Terminal → New Terminal** and choose **PowerShell** from the terminal dropdown. Run `py -3.13 --version` to confirm Python 3.13 is available.

## 2. Create the virtual environment and install the extractor

Run these commands once per download, from the project folder:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
```

Press **Ctrl+Shift+P**, run **Python: Select Interpreter**, and choose `.venv\Scripts\python.exe` from this project. If it isn’t listed, choose **Enter interpreter path** and browse to that file. The commands in this guide use the project interpreter directly, so activation is optional. [VS Code environment guide](https://code.visualstudio.com/docs/python/environments)

## 3. Prepare your input spreadsheet

Create your own **`candidates.xlsx`** beside `run.bat`. The private input workbook is excluded from GitHub. In cell **A1**, enter `LinkedIn URL`. Starting at **A2**, paste one real LinkedIn person profile URL per row, in the form `https://www.linkedin.com/in/profile-handle/`. Save the workbook. You can also use an existing `.xlsm` or `.csv` file by passing its path in the run command.

## 4. Set your People Data Labs API key

Both the CLI and GUI read your Person Enrichment API key from the `PDL_API_KEY` environment variable. Set it once per PowerShell session. Keep the key out of Python files, spreadsheets, and source control.

1. Open your People Data Labs account and locate an API key with **Person Enrichment** access. Then run the command below in the VS Code PowerShell terminal you’ll use for extraction.
2. When the command pauses, copy your Person Enrichment key from the [PDL dashboard](https://dashboard.peopledatalabs.com/).
3. Return to PowerShell and press **Enter**. The command reads the key from the clipboard without printing it.

```powershell
Read-Host 'Copy your PDL API key, then press Enter' | Out-Null; $env:PDL_API_KEY = ([string](Get-Clipboard -Raw)).Trim()
```

To check that the variable is set, run `.\run.bat login`. This local check uses no credits. The first profile lookup verifies the key with PDL.

## 5. Run one profile and open the JSON

Test one candidate from `candidates.xlsx` in the same PowerShell window.

```powershell
.\run.bat .\candidates.xlsx .\output_via_PDL_API --max-profiles 1 --no-open
```

If the terminal shows **1 OK**, expand **output_via_PDL_API → profiles** in the VS Code Explorer and click the JSON file named after the profile handle. You can also open the results folder from PowerShell:

```powershell
Invoke-Item .\output_via_PDL_API\profiles
```

For **0 OK**, check the terminal message and the `detail` column in `output_via_PDL_API\unreachable_profiles.xlsx` if that report was created. The run totals are in `output_via_PDL_API\run_summary.json`.

## 6. Run the full spreadsheet

```powershell
.\run.bat .\candidates.xlsx .\output_via_PDL_API --no-open
```

This starts at the beginning of the spreadsheet, including the profile used for the test. Each successful lookup can use a PDL credit. Running again in the same output folder replaces the JSON for each successful match. To keep both versions, pass a different output folder. If you open a new PowerShell terminal, repeat step 4 before running again. To use the GUI, run `.\run.bat gui` in the terminal where you set the key.

The input supports .xlsx, .xlsm, and .csv files. A normal run deduplicates URLs and issues one enrichment lookup per unique profile within the requested limit. A 429 response can trigger one retry. Use --workers to control concurrency and --max-profiles to cap lookups. Workers share the same account limits.

## Output and provider responses

- Matched profiles are written to `profiles/<slug>.json`. Name, headline, summary (About), location, work history, education, skills, certifications, languages, and contact fields are populated when returned. Field access depends on your PDL plan. Availability flags on the free plan are omitted from contact details.
- The profile includes `job_title`, `city`, `state` (state, province, or region), and `country` when PDL supplies text values. If the full location is unavailable, the extractor combines the available location parts. The current role appears first in Experience with dates ending in `Present` when PDL identifies it.
- PDL lookup misses are recorded as no_provider_match in unreachable_profiles.xlsx. The report distinguishes these misses from invalid URLs. run_summary.json includes counts for successful, unsuccessful, and unprocessed rows.
- Access errors and exhausted credits stop the run. The client honors rate-limit reset headers for waits up to 60 seconds and stops if the wait is longer or the retry is also limited. Requests already in flight may finish.
- Use the existing reparse commands for archived HTML from browser-based runs. PDL returns structured data directly.

The provider documents its lookup behavior, field entitlements, and permitted uses. [Person Enrichment](https://docs.peopledatalabs.com/docs/quickstart-person-enrichment-api) · [Field bundles](https://docs.peopledatalabs.com/docs/person-data-field-bundles) · [Acceptable data use](https://privacy.peopledatalabs.com/policies?name=acceptable-data-use-policy)

## Offline tests

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
```
